(object "{" @open "}" @close)
(array "[" @open "]" @close)

(string
  "\"" @open
  "\"" @close
  (#set! rainbow.exclude))
