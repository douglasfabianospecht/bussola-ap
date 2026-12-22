"""Domínio do Bússola com dados de exemplo.

Agrupa, de forma simplificada, o GestorInstancias, o GestorRoteiros, o
MotorProgresso e o ServicoAnalytics da arquitetura do Tópico 3. Nesta fase os
dados ficam em memória; a persistência (PostgreSQL) entra nas fases seguintes.

Tópico 4: as atividades do roteiro são criadas com o padrão Factory Method
(ver atividades.py).
Tópico 5: o roteiro passou a ser uma árvore UC -> tópicos -> atividades com o
padrão Composite (ver roteiro.py). As analíticas de progresso (percentagem,
atividades concluídas e em atraso, tópicos concluídos, em dia no tópico atual)
são calculadas perguntando à árvore, sem distinguir folhas de grupos.
"""
from datetime import date, datetime, timezone
from urllib.parse import quote

from atividades import criador_para
from roteiro import ElementoRoteiro, RoteiroUC, Topico

# Os 7 parâmetros entregues no Tópico 2 (json_params_url)
PARAMETROS = [
    {"name": "uc_codigo", "type": "text/plain"},
    {"name": "uc_nome", "type": "text/plain"},
    {"name": "roteiro_url", "type": "URL"},
    {"name": "tipologia_avaliacao", "type": "integer"},
    {"name": "data_inicio", "type": "text/plain"},
    {"name": "horas_semanais", "type": "integer"},
    {"name": "lembretes_ativos", "type": "boolean"},
]

# As 12 analíticas entregues no Tópico 2 (analytics_list_url)
CONTRATO_ANALYTICS = {
    "qualAnalytics": [
        {"name": "pagina_progresso", "type": "URL"},
        {"name": "grafico_horas", "type": "URL"},
        {"name": "ultima_reflexao", "type": "text/plain"},
    ],
    "quantAnalytics": [
        {"name": "acedeu_atividade", "type": "boolean"},
        {"name": "percentagem_roteiro", "type": "integer"},
        {"name": "topicos_concluidos", "type": "integer"},
        {"name": "atividades_concluidas", "type": "integer"},
        {"name": "atividades_em_atraso", "type": "integer"},
        {"name": "em_dia_topico_atual", "type": "boolean"},
        {"name": "horas_registadas", "type": "integer"},
        {"name": "dias_sem_atividade", "type": "integer"},
        {"name": "reflexoes_submetidas", "type": "integer"},
    ],
}

# Catálogo de UC (GestorRoteiros, simplificado)
UCS = [
    {"codigo": "22304", "nome": "Arquitetura e Padrões de Software"},
    {"codigo": "22290", "nome": "Investigação Operacional"},
    {"codigo": "IS", "nome": "Integração de Sistemas"},
]

# Roteiro de exemplo por UC, como viria do roteiro_url (GestorRoteiros).
# Cada item tem um "tipo" que escolhe o criador concreto (Factory Method).
ROTEIROS_EXEMPLO = {
    "22304": [
        {"id": "t1-contrato", "tipo": "leitura", "titulo": "Ler o contrato de aprendizagem", "topico": 1, "prazo": "2026-10-18", "horas_previstas": 2},
        {"id": "t1-forum", "tipo": "forum", "titulo": "Reflexão sobre o contrato", "topico": 1, "prazo": "2026-10-25", "horas_previstas": 2, "mensagens_minimas": 1},
        {"id": "t2-demeter", "tipo": "leitura", "titulo": "Artigo sobre a Lei de Demeter", "topico": 2, "prazo": "2026-10-25", "horas_previstas": 4},
        {"id": "t2-proposta", "tipo": "entrega", "titulo": "Proposta de Activity Provider", "topico": 2, "prazo": "2026-11-01", "horas_previstas": 8},
        {"id": "t3-estilos", "tipo": "leitura", "titulo": "Estilos arquitetónicos", "topico": 3, "prazo": "2026-11-08", "horas_previstas": 5},
        {"id": "t3-forum", "tipo": "forum", "titulo": "Debate sobre a arquitetura", "topico": 3, "prazo": "2026-11-15", "horas_previstas": 3, "mensagens_minimas": 2},
        {"id": "t3-arquitetura", "tipo": "entrega", "titulo": "Arquitetura do projeto", "topico": 3, "prazo": "2026-11-15", "horas_previstas": 10},
        {"id": "t4-gof", "tipo": "leitura", "titulo": "Padrões de criação (GoF)", "topico": 4, "prazo": "2026-11-29", "horas_previstas": 5},
        {"id": "t4-quiz", "tipo": "teste", "titulo": "Teste formativo sobre padrões", "topico": 4, "prazo": "2026-12-06", "horas_previstas": 1, "nota_minima": 50},
        {"id": "t4-url", "tipo": "entrega", "titulo": "URL de teste do projeto", "topico": 4, "prazo": "2026-11-22", "horas_previstas": 6},
        {"id": "t4-codigo", "tipo": "entrega", "titulo": "Código e diagramas do padrão", "topico": 4, "prazo": "2026-12-06", "horas_previstas": 9},
        {"id": "t5-estrutura", "tipo": "leitura", "titulo": "Padrões estruturais", "topico": 5, "prazo": "2026-12-20", "horas_previstas": 5},
    ],
}
UC_POR_OMISSAO = "22304"

# Nomes dos tópicos (nível intermédio da árvore)
NOMES_TOPICOS = {
    "22304": {1: "Contrato de aprendizagem", 2: "Design de software e Lei de Demeter",
              3: "Arquitetura e estilos arquitetónicos", 4: "Padrões de criação",
              5: "Padrões de estrutura"},
}

# Instâncias criadas por deploy (GestorInstancias, em memória)
INSTANCIAS = {}

# Registos de exemplo por estudante (Inven!RAstdID -> id da atividade -> registo)
REGISTOS_EXEMPLO = {
    "1001": {
        "t1-contrato": {"lida": True}, "t1-forum": {"mensagens": 2},
        "t2-demeter": {"lida": True}, "t2-proposta": {"submetida_em": "2026-10-31"},
        "t3-estilos": {"lida": True}, "t3-forum": {"mensagens": 3},
        "t3-arquitetura": {"submetida_em": "2026-11-15"},
        "t4-gof": {"lida": True}, "t4-url": {"submetida_em": "2026-11-22"},
        "t4-quiz": {"nota": 75},
    },
    "1002": {
        "t1-contrato": {"lida": True}, "t1-forum": {"mensagens": 1},
        "t2-demeter": {"lida": True}, "t2-proposta": {"submetida_em": "2026-11-03"},
        "t3-estilos": {"lida": True}, "t3-forum": {"mensagens": 1},
        "t4-quiz": {"nota": 40},
    },
}

# Valores que ainda não dependem do roteiro (registo de horas e reflexões)
EXEMPLOS = {
    "1001": {"acedeu_atividade": True, "horas_registadas": 52, "dias_sem_atividade": 1, "reflexoes_submetidas": 5,
             "ultima_reflexao": "Esta semana organizei melhor as leituras; falta-me tempo para o fórum."},
    "1002": {"acedeu_atividade": True, "horas_registadas": 21, "dias_sem_atividade": 6, "reflexoes_submetidas": 2,
             "ultima_reflexao": "Entrei tarde no semestre e ainda estou a recuperar o Tópico 3."},
}


def listar_ucs():
    return UCS


# ------------------------------------------------------- GestorRoteiros
def montar_roteiro(uc_codigo=UC_POR_OMISSAO) -> RoteiroUC:
    """Monta a árvore do roteiro (Composite). As folhas são criadas pelo
    criador do tipo de cada item (Factory Method) e penduradas no tópico."""
    if uc_codigo not in ROTEIROS_EXEMPLO:
        uc_codigo = UC_POR_OMISSAO
    nome_uc = next(u["nome"] for u in UCS if u["codigo"] == uc_codigo)
    raiz = RoteiroUC(uc_codigo, nome_uc)
    topicos = {}
    for item in ROTEIROS_EXEMPLO[uc_codigo]:
        atividade = criador_para(item["tipo"]).construir(item)
        n = atividade.topico
        if n not in topicos:
            topicos[n] = Topico(n, NOMES_TOPICOS.get(uc_codigo, {}).get(n))
            raiz.adicionar(topicos[n])
        topicos[n].adicionar(atividade)
    return raiz


# ----------------------------------------------------- GestorInstancias
def criar_instancia(activity_id, uc_codigo=UC_POR_OMISSAO):
    if activity_id not in INSTANCIAS:
        INSTANCIAS[activity_id] = {
            "criada_em": datetime.now(timezone.utc).isoformat(),
            "uc_codigo": uc_codigo,
            "roteiro": montar_roteiro(uc_codigo),
            "estudantes": {},
        }
    return INSTANCIAS[activity_id]


# ------------------------------------------------------- MotorProgresso
def calcular_progresso(roteiro: ElementoRoteiro, registos: dict, hoje: date) -> dict:
    """Client do Composite: faz as mesmas perguntas à UC e a cada tópico."""
    topicos = roteiro.topicos() if isinstance(roteiro, RoteiroUC) else []
    # tópico atual = o do próximo prazo ainda por chegar (ou o último tópico)
    futuras = sorted((a for a in roteiro.folhas() if a.prazo >= hoje), key=lambda a: a.prazo)
    atual = futuras[0].topico if futuras else (topicos[-1].numero if topicos else 0)
    return {
        "percentagem_roteiro": roteiro.percentagem(registos) or 0,  # contrato: inteiro
        "topicos_concluidos": sum(t.concluido(registos) for t in topicos),
        "atividades_concluidas": roteiro.contar_concluidas(registos),
        "atividades_em_atraso": roteiro.contar_em_atraso(registos, hoje),
        "em_dia_topico_atual": not any(t.contar_em_atraso(registos, hoje)
                                       for t in topicos if t.numero <= atual),
    }


# ------------------------------------------------------ ServicoAnalytics
def obter_analytics(activity_id, base_url, hoje=None):
    """Analíticas de todos os estudantes da instância."""
    hoje = hoje or date.today()
    instancia = criar_instancia(activity_id)
    resultado = []
    for std_id, v in EXEMPLOS.items():
        valores = {**v, **calcular_progresso(instancia["roteiro"], REGISTOS_EXEMPLO.get(std_id, {}), hoje)}
        q = f"activityID={quote(str(activity_id))}&stdID={std_id}"
        qualitativos = {
            "pagina_progresso": f"{base_url}/qual/pagina_progresso?{q}",
            "grafico_horas": f"{base_url}/qual/grafico_horas?{q}",
            "ultima_reflexao": v["ultima_reflexao"],
        }
        resultado.append({
            "inveniraStdID": std_id,
            # Cada indicador leva name, type e value, com o type do contrato
            # publicado em analytics_list_url (pedido do docente, dez. 2026).
            "quantAnalytics": [
                {"name": a["name"], "type": a["type"], "value": valores[a["name"]]}
                for a in CONTRATO_ANALYTICS["quantAnalytics"]
            ],
            "qualAnalytics": [
                {"name": a["name"], "type": a["type"], "value": qualitativos[a["name"]]}
                for a in CONTRATO_ANALYTICS["qualAnalytics"]
            ],
        })
    return resultado


def descrever_roteiro(activity_id, std_id=None, hoje=None):
    """Árvore do roteiro da instância. Com std_id, inclui o progresso do
    estudante em cada nó (a mesma chamada serve a UC, os tópicos e as folhas)."""
    raiz = criar_instancia(activity_id)["roteiro"]
    if std_id is None:
        return {"activityID": activity_id, **raiz.descrever()}
    registos = REGISTOS_EXEMPLO.get(std_id, {})
    return {"activityID": activity_id, "stdID": std_id,
            **raiz.descrever(registos, hoje or date.today())}


def pagina_qualitativa(tipo, activity_id, std_id, hoje=None):
    if tipo not in ("pagina_progresso", "grafico_horas") or std_id not in EXEMPLOS:
        return None
    roteiro = criar_instancia(activity_id)["roteiro"]
    v = {**EXEMPLOS[std_id], **calcular_progresso(roteiro, REGISTOS_EXEMPLO.get(std_id, {}), hoje or date.today())}
    if tipo == "pagina_progresso":
        registos = REGISTOS_EXEMPLO.get(std_id, {})
        linhas = "".join(
            f"<tr><td>{t.nome}</td><td style='text-align:right'>"
            f"{'—' if t.percentagem(registos) is None else str(t.percentagem(registos)) + '%'}</td>"
            f"<td style='text-align:right'>{t.contar_concluidas(registos)}/{t.contar_atividades()}</td>"
            f"<td style='text-align:right'>{t.contar_em_atraso(registos, hoje or date.today())}</td></tr>"
            for t in roteiro.topicos())
        corpo = (f"<p>Roteiro concluído: <b>{v['percentagem_roteiro']}%</b> · tópicos concluídos: "
                 f"{v['topicos_concluidos']} · atividades concluídas: {v['atividades_concluidas']} · "
                 f"em atraso: {v['atividades_em_atraso']}</p>"
                 f"<table style='border-collapse:collapse' cellpadding='4' border='1'>"
                 f"<tr><th>Tópico</th><th>%</th><th>Concluídas</th><th>Em atraso</th></tr>{linhas}</table>")
    else:
        horas = [8, 10, 7, 12, 9, 6][: max(1, v["horas_registadas"] // 9)]
        barras = "".join(
            f"<div style='display:flex;align-items:center;margin:3px 0'><span style='width:80px'>Semana {i+1}</span>"
            f"<div style='background:#1f3a68;height:14px;width:{h*20}px'></div><span>&nbsp;{h} h</span></div>"
            for i, h in enumerate(horas))
        corpo = f"<p>Horas registadas por semana (exemplo):</p>{barras}"
    return (f"<!DOCTYPE html><html lang='pt-PT'><meta charset='utf-8'><body style='font-family:Arial;margin:16px'>"
            f"<h3>Bússola · {tipo.replace('_', ' ')}</h3><p><small>Instância {activity_id} · estudante {std_id}"
            f" (dados de exemplo)</small></p>{corpo}</body></html>")
