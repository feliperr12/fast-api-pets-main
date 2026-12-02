
import logging

from fastapi import FastAPI, HTTPException, Path, Request
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError

from database import executar_sql


app = FastAPI(title="API de Tutores e Pets")


@app.exception_handler(MySQLError)
def erro_de_banco(request: Request, exc: MySQLError):
    logging.getLogger("uvicorn.error").error("Erro no MySQL: %s", exc)

    return JSONResponse(
        status_code=500,
        content={"detail": "Não foi possível acessar o banco de dados."}
    )


@app.get("/tutores")
def listar_tutores():
    sql = "SELECT id, nome, telefone FROM tutores ORDER BY id"

    tutores = executar_sql(sql)

    return tutores



@app.get("/pets")
def listar_pets():
    sql = """
        SELECT
            pets.id,
            pets.nome,
            pets.especie,
            tutores.nome AS tutor
        FROM pets,tutores
        WHERE pets.id_tutor = tutores.id
        ORDER BY pets.id
    """

    pets = executar_sql(sql)

    return pets



@app.get("/tutores/{tutor_id}")
def consultar_tutor(tutor_id: int = Path(gt=0)):
    sql = "SELECT id, nome, telefone FROM tutores WHERE id = %s"

    parametros = (tutor_id,)

    tutores = executar_sql(sql, parametros)

    if not tutores:
        raise HTTPException(
            status_code=404,
            detail="Tutor não encontrado"
        )

    return tutores[0]



@app.get("/pets/{pet_id}")
def consultar_pet(pet_id: int = Path(gt=0)):
    sql = "SELECT id, nome, especie, id_tutor FROM pets WHERE id = %s"

    parametros = (pet_id,)

    pets = executar_sql(sql, parametros)

    if not pets:
        raise HTTPException(
            status_code=404,
            detail="Pet não encontrado"
        )

    return pets[0]
