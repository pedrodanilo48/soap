from spyne import Application, rpc, ServiceBase, Iterable, Integer, Unicode, ComplexModel
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication
from werkzeug.serving import run_simple
import datetime

class Inscricao(ComplexModel):
    id = Integer
    aluno = Unicode
    curso = Unicode
    data = Unicode
    status = Unicode


banco_dados = {}

class GestorInscricoes(ServiceBase):
    
    @rpc(Unicode, Unicode, Unicode, _returns=Unicode)
    def RegistrarInscricao(ctx, nome, cpf, codigo_curso):
        id_novo = len(banco_dados) + 1
        data_atual = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        banco_dados[id_novo] = {
            "aluno": nome, 
            "curso": codigo_curso, 
            "data": data_atual,
            "status": "Ativa"
        }
        return f"Sucesso: Inscrição {id_novo} realizada para {nome} em {data_atual}."

    @rpc(Integer, _returns=Unicode)
    def ConsultarInscricao(ctx, id_inscricao):
        dados = banco_dados.get(id_inscricao)
        if dados:
            return f"<Detalhes><Aluno>{dados['aluno']}</Aluno><Curso>{dados['curso']}</Curso><Status>{dados['status']}</Status></Detalhes>"
        return "Erro: Inscrição não encontrada."

    @rpc(_returns=Iterable(Unicode))
    def ListarInscricoesAtivas(ctx):
        for id_ins, info in banco_dados.items():
            if info["status"] == "Ativa":
                yield f"ID: {id_ins} | Aluno: {info['aluno']} | Curso: {info['curso']}"

application = Application(
    [GestorInscricoes],
    tns='br.uern.inscricoes',
    in_protocol=Soap11(validator='soft'),
    out_protocol=Soap11()
)

if __name__ == '__main__':
    wsgi_app = WsgiApplication(application)
    print("Servidor SOAP da UERN rodando em http://localhost:8000")
    print("WSDL disponível em: http://localhost:8000/?wsdl")
    run_simple('0.0.0.0', 8000, wsgi_app)