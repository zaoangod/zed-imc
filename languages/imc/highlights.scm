(comment) @comment
(key (key_segment) @property)

(string) @string
(escape_sequence) @string.escape
(boolean) @boolean
[(integer) (float)] @number

"=" @operator
["." ","] @punctuation.delimiter
["{" "}" "[" "]"] @punctuation.bracket
