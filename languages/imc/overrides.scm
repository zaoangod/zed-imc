(string) @string
; Keep the insertion point inside the string while its closing quote is missing.
(string (MISSING "\"") @string.inclusive)
(comment) @comment.inclusive
