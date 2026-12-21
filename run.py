import duckdb,re
con=duckdb.connect('zippto.duckdb')
con.execute(open('sql/01_clean.sql').read())
for block in re.split(r'(?=^-- Q)',open('sql/02_questions.sql').read(),flags=re.M):
    if block.strip(): print(block.split()[1]); print(con.execute(block).df().to_string(index=False))
