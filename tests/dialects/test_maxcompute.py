from tests.dialects.test_dialect import Validator


class TestMaxCompute(Validator):
    dialect = "maxcompute"

    def test_maxcompute(self):
        self.validate_identity("SELECT 1")
        self.validate_identity("SELECT a, b FROM t WHERE c = 1")
        self.validate_identity("SELECT a FROM t1 JOIN t2 ON t1.id = t2.id")
        self.validate_identity("SELECT CAST(a AS STRING)")
        self.validate_identity("SELECT CAST(a AS BIGINT)")
        self.validate_identity("SELECT CAST(a AS DATETIME)")
        self.validate_identity("SELECT COALESCE(a, b, c)")
        self.validate_identity("SELECT IF(a > 0, 'positive', 'negative')")
        self.validate_identity("SELECT a FROM t CLUSTER BY a")
        self.validate_identity("SELECT a FROM t DISTRIBUTE BY a SORT BY a")

        self.validate_identity("SELECT CAST(a AS TINYINT)")
        self.validate_identity("SELECT CAST(a AS SMALLINT)")
        self.validate_identity("SELECT CAST(a AS INT)")
        self.validate_identity("SELECT CAST(a AS FLOAT)")
        self.validate_identity("SELECT CAST(a AS DOUBLE)")
        self.validate_identity("SELECT CAST(a AS DECIMAL)")
        self.validate_identity("SELECT CAST(a AS BOOLEAN)")
        self.validate_identity("SELECT CAST(a AS BINARY)")
        self.validate_identity("SELECT CAST(a AS DATE)")
        self.validate_identity("SELECT CAST(a AS TIMESTAMP)")

    def test_ddl(self):
        self.validate_identity("CREATE TABLE t (a STRING, b BIGINT)")
        self.validate_identity("CREATE TABLE IF NOT EXISTS t (a STRING)")
        self.validate_identity(
            "CREATE TABLE t (a STRING, b BIGINT) PARTITIONED BY (ds STRING)"
        )
        self.validate_identity("CREATE TABLE t (a STRING) COMMENT 'test table'")
        self.validate_identity("CREATE TABLE t (a STRING) LIFECYCLE 7")
        self.validate_identity(
            "CREATE TABLE t (a STRING) PARTITIONED BY (ds STRING) LIFECYCLE 30"
        )
        self.validate_identity("CREATE TABLE t (a STRING) TBLPROPERTIES ('k'='v')")
        self.validate_identity("INSERT OVERWRITE TABLE t SELECT * FROM s")
        self.validate_identity(
            "INSERT OVERWRITE TABLE t PARTITION(ds = '2024') SELECT * FROM s"
        )

    def test_cte(self):
        self.validate_identity("WITH cte AS (SELECT 1 AS a) SELECT * FROM cte")
        self.validate_identity(
            "WITH a AS (SELECT 1 AS x), b AS (SELECT 2 AS y) SELECT * FROM a CROSS JOIN b"
        )

    def test_dateadd(self):
        self.validate_identity("SELECT DATEADD(col, 1, 'DAY')")
        self.validate_identity("SELECT DATEADD(col, -1, 'MONTH')")
        self.validate_identity("SELECT DATEADD(col, 3, 'YEAR')")
        self.validate_identity("SELECT DATEADD(col, 1, 'HOUR')")

        self.validate_all(
            "SELECT DATEADD(col, 1, 'DAY')",
            write={
                "hive": "SELECT DATE_ADD(col, 1)",
            },
        )

    def test_datediff(self):
        self.validate_identity("SELECT DATEDIFF(a, b, 'DAY')")
        self.validate_identity("SELECT DATEDIFF(a, b, 'MONTH')")

        self.validate_all(
            "SELECT DATEDIFF(a, b, 'DAY')",
            write={
                "hive": "SELECT DATEDIFF(a, b)",
            },
        )

    def test_datepart(self):
        self.validate_identity("SELECT DATEPART(col, 'YEAR')")
        self.validate_identity("SELECT DATEPART(col, 'MONTH')")
        self.validate_identity("SELECT DATEPART(col, 'DAY')")
        self.validate_identity("SELECT DATEPART(col, 'HOUR')")

        self.validate_all(
            "SELECT DATEPART(col, 'YEAR')",
            write={
                "hive": "SELECT EXTRACT(YEAR FROM col)",
            },
        )
        self.validate_all(
            "SELECT DATEPART(col, 'MONTH')",
            read={
                "hive": "SELECT EXTRACT(MONTH FROM col)",
            },
        )

    def test_datetrunc(self):
        self.validate_identity("SELECT DATETRUNC(col, 'DAY')")
        self.validate_identity("SELECT DATETRUNC(col, 'MONTH')")

    def test_time(self):
        self.validate_identity("SELECT GETDATE()")
        self.validate_identity("SELECT TO_CHAR(col, 'yyyy-mm-dd')")
        self.validate_identity("SELECT TO_CHAR(col, 'yyyy-mm-dd hh:mi:ss')")

        self.validate_all(
            "SELECT GETDATE()",
            read={
                "hive": "SELECT CURRENT_TIMESTAMP()",
            },
            write={
                "hive": "SELECT CURRENT_TIMESTAMP()",
                "maxcompute": "SELECT GETDATE()",
            },
        )

        self.validate_all(
            "SELECT TO_CHAR(col, 'yyyy-mm-dd')",
            write={
                "hive": "SELECT DATE_FORMAT(col, 'yyyy-MM-dd')",
            },
        )

    def test_functions(self):
        self.validate_identity("SELECT TOLOWER('ABC')", "SELECT LOWER('ABC')")
        self.validate_identity("SELECT TOUPPER('abc')", "SELECT UPPER('abc')")
        self.validate_identity("SELECT SIZE(arr)")
        self.validate_identity("SELECT COLLECT_LIST(a)")
        self.validate_identity("SELECT COLLECT_SET(a)")
        self.validate_identity("SELECT SPLIT(a, ',')")
        self.validate_identity("SELECT GET_JSON_OBJECT(a, '$.b')")
        self.validate_identity("SELECT LENGTH(a)")

    def test_join(self):
        self.validate_identity("SELECT * FROM t1 LEFT SEMI JOIN t2 ON t1.a = t2.a")
        self.validate_identity("SELECT * FROM t1 LEFT ANTI JOIN t2 ON t1.a = t2.a")
        self.validate_identity(
            "SELECT * FROM t1 FULL OUTER JOIN t2 ON t1.a = t2.a"
        )

    def test_lateral_view(self):
        self.validate_identity(
            "SELECT a, col FROM t LATERAL VIEW EXPLODE(arr) tmp AS col"
        )
        self.validate_identity(
            "SELECT a, k, v FROM t LATERAL VIEW EXPLODE(m) tmp AS k, v"
        )

    def test_set_operations(self):
        self.validate_identity(
            "SELECT * FROM t1 EXCEPT SELECT * FROM t2",
            "SELECT * FROM t1 EXCEPT SELECT * FROM t2",
        )
        self.validate_identity("SELECT * FROM t1 UNION ALL SELECT * FROM t2")
        self.validate_identity("SELECT * FROM t1 INTERSECT SELECT * FROM t2")

        self.validate_all(
            "SELECT * FROM t1 EXCEPT SELECT * FROM t2",
            read={
                "maxcompute": "SELECT * FROM t1 MINUS SELECT * FROM t2",
            },
        )

    def test_rlike(self):
        self.validate_identity("SELECT * FROM t WHERE a RLIKE 'pattern'")
