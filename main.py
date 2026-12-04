
import logging

from fastapi import FastAPI, HTTPException, Path, Request
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError

from database import executar_sql, executar_comando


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


@app.delete("/pets/{pet_id}")
def deletar_pet(pet_id: int = Path(gt=0)):
    sql = "DELETE FROM pets WHERE id = %s"

    parametros = (pet_id,)

    resultado = executar_comando(sql, parametros)

    if resultado == 0:
        raise HTTPException(
            status_code=404,
            detail="Pet não encontrado"
        )

    return {"mensagem": "Pet excluído com sucesso"}



@app.delete("/tutores/{tutor_id}")
def deletar_tutor(tutor_id: int = Path(gt=0)):
    sql = "SELECT id FROM tutores WHERE id = %s"
    parametros = (tutor_id,)

    tutores = executar_sql(sql, parametros)

    if not tutores:
        raise HTTPException(
            status_code=404,
            detail="Tutor não encontrado"
        )

    sql = "SELECT id FROM pets WHERE id_tutor = %s"
    pets = executar_sql(sql, parametros)

    if pets:
        raise HTTPException(
            status_code=409,
            detail="Não é possível excluir um tutor que possui pets"
        )

    sql = "DELETE FROM tutores WHERE id = %s"
    resultado = executar_comando(sql, parametros)

    return {"mensagem": "Tutor excluído com sucesso"}
