const keySegment = /[A-Za-z_$][A-Za-z0-9_$]*/;
const hex4 = /[0-9A-Fa-f]{4}/;

// Exclude UTF-16 surrogates, which are not Unicode scalar values.
const bmpScalar = /([0-9A-Ca-cE-Fe-f][0-9A-Fa-f]|[Dd][0-7])[0-9A-Fa-f]{2}/;

module.exports = grammar({
  name: "imc",

  // Line breaks and comments are only legal in specific positions.
  extras: _ => [/[ \t]+/],

  rules: {
    document: $ => seq(
      repeat(seq(optional($.pair), optional($.comment), $._newline)),
      optional($.pair),
      optional($.comment),
    ),

    _newline: _ => /\r\n|[\r\n]/,
    // Keep NUL separate so the generated lexer distinguishes it from end-of-input.
    comment: _ => /#([^\r\n\x00]+|\x00)*/,

    pair: $ => seq(field("key", $.key), "=", field("value", $._value)),
    key: $ => seq(
      $.key_segment,
      repeat(seq(token.immediate("."), alias(token.immediate(keySegment), $.key_segment))),
    ),
    key_segment: _ => keySegment,

    _value: $ => choice($.string, $.integer, $.float, $.boolean, $.object, $.array),

    string: $ => seq(
      '"',
      repeat(choice($._string_content, $.escape_sequence)),
      token.immediate('"'),
    ),
    _string_content: _ => token.immediate(/[^"\\\x00-\x08\x0a-\x1f\x7f]+/),
    escape_sequence: _ => token.immediate(seq("\\", choice(
      /["\\btnfr]/,
      seq("u", bmpScalar),
      seq("U", choice(
        seq("0000", bmpScalar),
        seq(/000[1-9A-Fa-f]|0010/, hex4),
      )),
    ))),

    integer: _ => /[+-]?[0-9]+/,
    float: _ => /[+-]?[0-9]+(\.[0-9]*([eE][+-]?[0-9]+)?|[eE][+-]?[0-9]+)/,
    boolean: _ => choice("true", "false"),

    object: $ => seq("{", repeat($._trivia), optional(commaList($, $.pair)), "}"),
    array: $ => seq(
      "[",
      repeat($._trivia),
      // Each list selects one type for all its immediate elements.
      optional(choice(
        ...[$.string, $.integer, $.float, $.boolean, $.object, $.array]
          .map(type => commaList($, type)),
      )),
      "]",
    ),
    _trivia: $ => choice($._newline, $.comment),
  },
});

function commaList($, element) {
  const trivia = repeat($._trivia);
  return seq(element, trivia, repeat(seq(",", trivia, element, trivia)), optional(seq(",", trivia)));
}
