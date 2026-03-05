from __future__ import annotations

import typing as t

from sqlglot import exp
from sqlglot.dialects.hive import Hive
from sqlglot.dialects.dialect import (
    build_formatted_time,
    unit_to_str,
)
from sqlglot.helper import seq_get


def _build_dateadd(args: t.List) -> exp.DateAdd:
    return exp.DateAdd(
        this=seq_get(args, 0),
        expression=seq_get(args, 1),
        unit=seq_get(args, 2),
    )


def _build_datediff(args: t.List) -> exp.DateDiff:
    return exp.DateDiff(
        this=seq_get(args, 0),
        expression=seq_get(args, 1),
        unit=seq_get(args, 2),
    )


def _build_datetrunc(args: t.List) -> exp.TimestampTrunc:
    return exp.TimestampTrunc(
        this=seq_get(args, 0),
        unit=exp.var(seq_get(args, 1)),
    )


class MaxCompute(Hive):
    ALIAS_POST_TABLESAMPLE = True
    IDENTIFIERS_CAN_START_WITH_DIGIT = True
    SUPPORTS_USER_DEFINED_TYPES = False
    SAFE_DIVISION = True

    TIME_MAPPING = {
        "yyyy": "%Y",
        "yy": "%y",
        "mm": "%m",
        "dd": "%d",
        "hh": "%H",
        "mi": "%M",
        "ss": "%S",
        "ff3": "%f",
    }

    DATE_FORMAT = "'yyyy-mm-dd'"
    TIME_FORMAT = "'yyyy-mm-dd hh:mi:ss'"

    class Tokenizer(Hive.Tokenizer):
        QUOTES = ["'"]

    class Parser(Hive.Parser):
        FUNCTIONS = {
            **Hive.Parser.FUNCTIONS,
            "DATEADD": _build_dateadd,
            "DATEDIFF": _build_datediff,
            "DATEPART": lambda args: exp.Extract(
                this=exp.var(seq_get(args, 1)),
                expression=seq_get(args, 0),
            ),
            "DATETRUNC": _build_datetrunc,
            "GETDATE": lambda args: exp.CurrentTimestamp(),
            "TO_CHAR": build_formatted_time(exp.TimeToStr, "maxcompute"),
            "TOLOWER": exp.Lower.from_arg_list,
            "TOUPPER": exp.Upper.from_arg_list,
        }

        PROPERTY_PARSERS = {
            **Hive.Parser.PROPERTY_PARSERS,
            "LIFECYCLE": lambda self: self.expression(
                exp.LifecycleProperty, this=self._parse_number()
            ),
        }

    class Generator(Hive.Generator):
        TYPE_MAPPING = {
            **Hive.Generator.TYPE_MAPPING,
            exp.DType.DATETIME: "DATETIME",
        }

        RESERVED_KEYWORDS = {
            "add",
            "all",
            "alter",
            "analyze",
            "and",
            "archive",
            "array",
            "as",
            "asc",
            "before",
            "between",
            "bigint",
            "binary",
            "blob",
            "boolean",
            "both",
            "bucket",
            "buckets",
            "by",
            "cascade",
            "case",
            "cast",
            "cfile",
            "change",
            "cluster",
            "clustered",
            "clusterstatus",
            "collection",
            "column",
            "columns",
            "comment",
            "compute",
            "concatenate",
            "continue",
            "create",
            "cross",
            "current",
            "cursor",
            "data",
            "database",
            "databases",
            "date",
            "datetime",
            "dbproperties",
            "decimal",
            "deferred",
            "delete",
            "delimited",
            "desc",
            "describe",
            "directory",
            "disable",
            "distinct",
            "distribute",
            "div",
            "double",
            "drop",
            "else",
            "enable",
            "end",
            "except",
            "escaped",
            "exclusive",
            "exists",
            "explain",
            "export",
            "extended",
            "external",
            "false",
            "fetch",
            "fields",
            "fileformat",
            "first",
            "float",
            "following",
            "format",
            "formatted",
            "from",
            "full",
            "function",
            "functions",
            "grant",
            "group",
            "having",
            "hold_ddltime",
            "idxproperties",
            "if",
            "import",
            "in",
            "index",
            "indexes",
            "inpath",
            "inputdriver",
            "inputformat",
            "insert",
            "int",
            "intersect",
            "into",
            "is",
            "items",
            "join",
            "keys",
            "lateral",
            "left",
            "lifecycle",
            "like",
            "limit",
            "lines",
            "load",
            "local",
            "location",
            "lock",
            "locks",
            "long",
            "map",
            "mapjoin",
            "materialized",
            "minus",
            "msck",
            "not",
            "no_drop",
            "null",
            "of",
            "offline",
            "offset",
            "on",
            "option",
            "or",
            "order",
            "out",
            "outer",
            "outputdriver",
            "outputformat",
            "over",
            "overwrite",
            "partition",
            "partitioned",
            "partitionproperties",
            "partitions",
            "percent",
            "plus",
            "preceding",
            "preserve",
            "procedure",
            "purge",
            "range",
            "rcfile",
            "read",
            "readonly",
            "reads",
            "rebuild",
            "recordreader",
            "recordwriter",
            "reduce",
            "regexp",
            "rename",
            "repair",
            "replace",
            "restrict",
            "revoke",
            "right",
            "rlike",
            "row",
            "rows",
            "schema",
            "schemas",
            "select",
            "semi",
            "sequencefile",
            "serde",
            "serdeproperties",
            "set",
            "shared",
            "show",
            "show_database",
            "smallint",
            "sort",
            "sorted",
            "ssl",
            "statistics",
            "status",
            "stored",
            "streamtable",
            "string",
            "struct",
            "table",
            "tables",
            "tablesample",
            "tblproperties",
            "temporary",
            "terminated",
            "textfile",
            "then",
            "timestamp",
            "tinyint",
            "to",
            "touch",
            "transform",
            "trigger",
            "true",
            "type",
            "unarchive",
            "unbounded",
            "undo",
            "union",
            "uniontype",
            "uniquejoin",
            "unlock",
            "unsigned",
            "update",
            "use",
            "using",
            "utc",
            "utc_tmestamp",
            "view",
            "when",
            "where",
            "while",
        }

        PROPERTIES_LOCATION = {
            **Hive.Generator.PROPERTIES_LOCATION,
            exp.LifecycleProperty: exp.Properties.Location.POST_EXPRESSION,
        }

        TRANSFORMS = {
            **Hive.Generator.TRANSFORMS,
            exp.DateAdd: lambda self, e: self.func(
                "DATEADD", e.this, e.expression, unit_to_str(e)
            ),
            exp.DateDiff: lambda self, e: self.func(
                "DATEDIFF", e.this, e.expression, unit_to_str(e)
            ),
            exp.DateSub: lambda self, e: self.func(
                "DATEADD", e.this, e.expression * -1, unit_to_str(e)
            ),
            exp.TsOrDsAdd: lambda self, e: self.func(
                "DATEADD", e.this, e.expression, unit_to_str(e)
            ),
            exp.TsOrDsDiff: lambda self, e: self.func(
                "DATEDIFF", e.this, e.expression, unit_to_str(e)
            ),
            exp.TimestampTrunc: lambda self, e: self.func(
                "DATETRUNC", e.this, unit_to_str(e)
            ),
        }

        def lifecycleproperty_sql(self, expression: exp.LifecycleProperty) -> str:
            return f"LIFECYCLE {self.sql(expression, 'this')}"

        def extract_sql(self, expression: exp.Extract) -> str:
            this = expression.this
            unit = exp.Literal.string(this.name) if this else None
            return self.func("DATEPART", expression.expression, unit)

        def currenttimestamp_sql(self, expression: exp.CurrentTimestamp) -> str:
            return "GETDATE()"

        def timetostr_sql(self, expression: exp.TimeToStr) -> str:
            this = expression.this
            if isinstance(this, exp.TimeStrToTime):
                this = this.this
            return self.func("TO_CHAR", this, self.format_time(expression))

        def groupconcat_sql(self, expression: exp.GroupConcat) -> str:
            return self.func(
                "WM_CONCAT",
                expression.args.get("separator") or exp.Literal.string(","),
                expression.this,
            )
