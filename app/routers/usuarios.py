# app/routers/usuarios.py
from fastapi import APIRouter, Depends, HTTPException, Body
from ..models import UsuarioLogin, UsuarioCadastro
from ..auth import get_usuario, gerar_hash, autenticar_usuario, criar_token, get_usuario_atual,listar_usuarios
from ..database import usuarios
from ..config import ACCESS_TOKEN_EXPIRE_MINUTES
from datetime import timedelta
from ..viacep import buscar_cep

router = APIRouter(prefix="/usuarios", tags=["Usuários"])

@router.get("/test")
def test():
    return {"mensagem": "OK, tudo certo!"}

@router.post("/registro")
def registrar(usuariox: UsuarioCadastro , usuario=Depends(get_usuario_atual)):
    if get_usuario(usuariox.username):
        raise HTTPException(status_code=400, detail='Usuário já existe')
    hash_senha = gerar_hash(usuariox.password)
   
    try:
        endereco = buscar_cep(usuariox.cep)
    except HTTPException as e:
        raise e

    usuarios.insert_one({
        "username": usuariox.username,
        "password": hash_senha,
        "cep": usuariox.cep,
        "logradouro": endereco.get("logradouro"),
        "bairro": endereco.get("bairro"),
        "cidade": endereco.get("localidade"),
        "uf": endereco.get("uf"),
    
    })
    return {"mensagem": "Usuário registrado com sucesso!"} 

@router.post("/login")
def logar(usuario: UsuarioLogin):
    autenticado = autenticar_usuario(usuario.username, usuario.password)

    if not autenticado:
        raise HTTPException(status_code=400, detail='Usuário ou Senha Inválidos')

    access_token = criar_token(
        data={"sub":autenticado["username"]},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
     )
     
    return {"token": access_token, "expires": timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)} 

@router.get("/listar")
def lista( usuario=Depends(get_usuario_atual)):
    listagem = list(usuarios.find( '_id', '{}', listar_usuarios))
    return {"listagem":listagem}

@router.put("/usuarios/{user_id}")
def atualizar_usuario(
    novos_dados: dict = Body(...),
    usuario_atual=Depends(get_usuario_atual)
):
    username = usuario_atual["username"]

    usuario_existente = get_usuario(username)
    if not usuario_existente:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

        atualizacoes = {}

    if "password" in novos_dados:
        atualizacoes["password"] = gerar_hash(novos_dados["password"])

    if "cep" in novos_dados:
        endereco = buscar_cep(novos_dados["cep"])
        atualizacoes["cep"] = novos_dados["cep"]
        atualizacoes.update({
            "logradouro": endereco.get("logradouro"),
            "bairro": endereco.get("bairro"),
            "cidade": endereco.get("localidade"),
            "uf": endereco.get("uf"),
        })

    if not atualizacoes:
        raise HTTPException(status_code=400, detail="Nenhum campo válido para atualizar")

        usuarios.update_one(
        {"username": username},
        {"$set": atualizacoes}
         )

    return {"mensagem": "Usuário atualizado com sucesso!"}

@router.delete("/usuarios/{user_id}")
def deletar(usuario=Depends(get_usuario_atual)):
    username = usuario["username"]

    usuario_existente = get_usuario(username)
    if not usuario_existente:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

        deletar = usuarios.delete_one(
           {"username":username}
        )