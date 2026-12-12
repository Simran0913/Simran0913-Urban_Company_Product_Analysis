"""Read the original JSON corpus incrementally to avoid a large startup memory spike.
The returned Python object has the same data as json.load; no review is filtered.
"""
import json
import sys


def load_corpus(path):
    decoder = json.JSONDecoder(object_pairs_hook=lambda pairs: {sys.intern(k): v for k, v in pairs})
    with open(path, encoding='utf-8') as f:
        buf = ''
        pos = 0
        eof = False

        def more():
            nonlocal buf, pos, eof
            block = f.read(65536)
            buf = buf[pos:] + block
            pos = 0
            eof = not block

        def peek():
            nonlocal pos
            while True:
                while pos < len(buf) and buf[pos].isspace():
                    pos += 1
                if pos < len(buf):
                    return buf[pos]
                if eof:
                    return ''
                more()

        def expect(char):
            nonlocal pos
            if peek() != char:
                raise ValueError(f'Invalid corpus: expected {char!r}')
            pos += 1

        def value():
            nonlocal pos
            peek()
            while True:
                try:
                    result, end = decoder.raw_decode(buf, pos)
                    # A scalar can end exactly at the chunk boundary; refill to
                    # ensure that it is not the prefix of a longer number.
                    if not eof and (end == len(buf) or buf[end] not in " \t\r\n,]}:"):
                        more()
                        continue
                    pos = end
                    return result
                except json.JSONDecodeError:
                    if eof:
                        raise
                    more()

        def array():
            expect('[')
            out = []
            if peek() != ']':
                while True:
                    out.append(value())
                    if peek() != ',':
                        break
                    expect(',')
            expect(']')
            return out

        expect('{')
        data = {}
        if peek() != '}':
            while True:
                key = value()
                expect(':')
                data[key] = array() if key == 'reviews' else value()
                if peek() != ',':
                    break
                expect(',')
        expect('}')
        if peek():
            raise ValueError('Unexpected trailing corpus data')
        return data
