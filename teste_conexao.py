from database import executar_sql

tutores = executar_sql("SELECT * FROM tutores")

print(tutores)