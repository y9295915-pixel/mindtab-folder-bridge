"""Build a UTF-8 import copy for MindTab 0.3.1 without touching the source."""
import argparse
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


class Bookmarks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lines = ['<!DOCTYPE NETSCAPE-Bookmark-file-1>', '<META charset="UTF-8">',
                      '<TITLE>Bookmarks</TITLE>', '<H1>Bookmarks</H1>', '<DL><p>',
                      '<DT><H3 PERSONAL_TOOLBAR_FOLDER="true">Bookmarks bar</H3>', '<DL><p>']
        self.urls = set()
        self.stack = []
        self.started = False
        self.pending = None
        self.field = None

    def require(self, condition, reason='Unexpected bookmark structure'):
        if not condition:
            raise ValueError(f'Line {self.getpos()[0]}: {reason}')

    def handle_starttag(self, tag, attrs):
        self.require(not self.field)
        if tag in ('dt', 'p', 'html', 'head', 'body', 'meta'):
            return
        if tag == 'dl':
            if not self.started:
                self.started = True
                self.stack.append(False)
            else:
                self.require(self.stack and self.pending is not None)
                self.stack.append(self.pending)
                self.pending = None
            return
        if tag in ('title', 'h1'):
            self.require(not self.started)
        else:
            self.require(tag in ('a', 'h3') and self.stack and self.pending is None)
        self.field = tag
        self.attrs = dict(attrs)
        self.require(len(attrs) == len(self.attrs), 'Duplicate attribute')
        self.text = []

    def handle_data(self, data):
        if self.field:
            self.text.append(data)
        else:
            self.require(not data.strip())

    def handle_endtag(self, tag):
        if tag in ('dt', 'p', 'html', 'head', 'body'):
            self.require(not self.field)
            return
        if tag == 'dl':
            self.require(self.stack and not self.field and self.pending is None)
            if self.stack.pop():
                self.lines.append('</DL><p>')
            return
        self.require(self.field == tag)
        self.field = None
        label = escape(''.join(self.text).strip())
        date = self.attrs.get('add_date') or ''
        stamp = f' ADD_DATE="{date}"' if date.isascii() and date.isdigit() else ''
        if tag == 'h3':
            toolbar = (self.attrs.get('personal_toolbar_folder') or '').lower() == 'true'
            self.pending = not (len(self.stack) == 1 and toolbar)
            if self.pending:
                self.require(label, 'Empty folder name')
                self.lines.extend([f'<DT><H3{stamp}>{label}</H3>', '<DL><p>'])
        elif tag == 'a':
            url = self.attrs.get('href') or ''
            self.require(url.lower().startswith(('http://', 'https://'))
                         and not any(ord(c) < 33 for c in url)
                         and urlsplit(url).hostname, 'Expected an HTTP(S) bookmark')
            self.require(url not in self.urls, 'Duplicate URL: resolve before import')
            self.urls.add(url)
            self.require(len(self.urls) <= 2000, 'MindTab limit is 2000 new bookmarks')
            self.lines.append(f'<DT><A HREF="{escape(url)}"{stamp}>{label}</A>')


def convert(html):
    parser = Bookmarks()
    parser.feed(html)
    parser.close()
    parser.require(not parser.stack and not parser.field and parser.urls, 'Empty or incomplete file')
    return '\n'.join(parser.lines + ['</DL><p>', '</DL><p>', '']), len(parser.urls)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source', type=Path)
    cli.add_argument('output', type=Path)
    args = cli.parse_args()
    try:
        result, count = convert(args.source.read_text(encoding='utf-8-sig'))
        with args.output.open('xb') as out:
            out.write(result.encode())
    except (OSError, ValueError) as error:
        cli.error(str(error))
    print(f'Created import copy for {count} bookmarks.')
