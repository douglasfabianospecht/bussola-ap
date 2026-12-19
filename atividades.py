"""Padrão de criação Factory Method aplicado às atividades do roteiro de uma UC.

O caso do projeto
-----------------
O roteiro de uma UC (GestorRoteiros) chega como uma lista de itens com um campo
"tipo": leitura, teste formativo, participação em fórum ou entrega. Cada tipo de
atividade tem uma regra diferente para dizer se está concluída (ler, atingir a
nota mínima, publicar n mensagens, submeter). O MotorProgresso e o
ServicoAnalytics só precisam de saber perguntar "estás concluída?" e "estás em
atraso?"; não devem depender das classes concretas.

Participantes (nomes do GoF entre parênteses)
---------------------------------------------
  Atividade            (Product)          interface comum das atividades
  Leitura, TesteFormativo,
  ParticipacaoForum, Entrega  (ConcreteProduct)
  CriadorAtividade     (Creator)          declara o factory method criar_atividade()
                                          e a operação construir(), que o usa
  CriadorLeitura, CriadorTesteFormativo,
  CriadorParticipacaoForum, CriadorEntrega  (ConcreteCreator)

Acrescentar um tipo novo (por exemplo, "e-fólio") obriga a criar uma subclasse de
Atividade, uma subclasse de CriadorAtividade e a registá-la em CRIADORES. O código
que calcula o progresso e as analíticas não muda.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date

from roteiro import ElementoRoteiro


# ============================================================== Product
@dataclass
class Atividade(ElementoRoteiro):
    """Atividade de um roteiro de UC.

    Product no Factory Method (Tópico 4) e Leaf no Composite (Tópico 5): é a
    folha da árvore UC -> tópicos -> atividades definida em roteiro.py."""
    id: str
    titulo: str
    topico: int
    prazo: date
    horas_previstas: int

    tipo = "atividade"

    @abstractmethod
    def concluida(self, registo: dict) -> bool:
        """Diz se o registo do estudante cumpre a regra de conclusão deste tipo."""

    def em_atraso(self, registo: dict, hoje: date) -> bool:
        return hoje > self.prazo and not self.concluida(registo)

    # ---- operações do Component (Composite), respondidas pela folha
    @property
    def nome(self):
        return self.titulo

    def contar_atividades(self):
        return 1

    def contar_concluidas(self, registos):
        return int(self.concluida(registos.get(self.id, {})))

    def contar_em_atraso(self, registos, hoje):
        return int(self.em_atraso(registos.get(self.id, {}), hoje))

    def prazo_final(self):
        return self.prazo

    def folhas(self):
        return [self]

    def descrever(self, registos=None, hoje=None) -> dict:
        d = {"id": self.id, "tipo": self.tipo, "classe": type(self).__name__,
             "titulo": self.titulo, "topico": self.topico,
             "prazo": self.prazo.isoformat(), "horas_previstas": self.horas_previstas}
        if registos is not None:
            d["concluido"] = self.concluido(registos)
            if hoje is not None:
                d["em_atraso"] = bool(self.contar_em_atraso(registos, hoje))
        return d


# ====================================================== ConcreteProducts
@dataclass
class Leitura(Atividade):
    tipo = "leitura"

    def concluida(self, registo):
        return bool(registo.get("lida"))


@dataclass
class TesteFormativo(Atividade):
    nota_minima: int = 50
    tipo = "teste"

    def concluida(self, registo):
        return registo.get("nota", -1) >= self.nota_minima

    def descrever(self, registos=None, hoje=None):
        return {**super().descrever(registos, hoje), "nota_minima": self.nota_minima}


@dataclass
class ParticipacaoForum(Atividade):
    mensagens_minimas: int = 1
    tipo = "forum"

    def concluida(self, registo):
        return registo.get("mensagens", 0) >= self.mensagens_minimas

    def descrever(self, registos=None, hoje=None):
        return {**super().descrever(registos, hoje), "mensagens_minimas": self.mensagens_minimas}


@dataclass
class Entrega(Atividade):
    tipo = "entrega"

    def concluida(self, registo):
        return bool(registo.get("submetida_em"))


# ============================================================== Creator
class CriadorAtividade(ABC):
    """Creator: a operação construir() trata do que é comum a todos os tipos
    (validar e converter os campos base) e delega no factory method
    criar_atividade() a decisão de qual classe concreta instanciar."""

    def construir(self, dados: dict) -> Atividade:
        for campo in ("id", "titulo", "topico", "prazo"):
            if campo not in dados:
                raise ValueError(f"Atividade sem o campo obrigatório '{campo}': {dados}")
        comuns = {
            "id": str(dados["id"]),
            "titulo": dados["titulo"],
            "topico": int(dados["topico"]),
            "prazo": date.fromisoformat(dados["prazo"]),
            "horas_previstas": int(dados.get("horas_previstas", 1)),
        }
        return self.criar_atividade(comuns, dados)

    @abstractmethod
    def criar_atividade(self, comuns: dict, dados: dict) -> Atividade:
        """Factory method: cada subclasse decide que Atividade cria."""


# ===================================================== ConcreteCreators
class CriadorLeitura(CriadorAtividade):
    def criar_atividade(self, comuns, dados):
        return Leitura(**comuns)


class CriadorTesteFormativo(CriadorAtividade):
    def criar_atividade(self, comuns, dados):
        return TesteFormativo(**comuns, nota_minima=int(dados.get("nota_minima", 50)))


class CriadorParticipacaoForum(CriadorAtividade):
    def criar_atividade(self, comuns, dados):
        return ParticipacaoForum(**comuns, mensagens_minimas=int(dados.get("mensagens_minimas", 1)))


class CriadorEntrega(CriadorAtividade):
    def criar_atividade(self, comuns, dados):
        return Entrega(**comuns)


# Registo tipo -> criador concreto (o GestorRoteiros escolhe o criador por aqui)
CRIADORES = {
    "leitura": CriadorLeitura(),
    "teste": CriadorTesteFormativo(),
    "forum": CriadorParticipacaoForum(),
    "entrega": CriadorEntrega(),
}


def criador_para(tipo: str) -> CriadorAtividade:
    try:
        return CRIADORES[tipo]
    except KeyError:
        raise ValueError(f"Tipo de atividade desconhecido: {tipo!r}") from None
