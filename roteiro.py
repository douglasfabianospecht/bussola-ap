"""Padrão de estrutura Composite aplicado ao roteiro de uma UC.

O caso do projeto
-----------------
O roteiro de uma UC é uma árvore: a UC tem tópicos e cada tópico tem
atividades (leitura, teste formativo, fórum, entrega). O Bússola precisa de
fazer as mesmas perguntas a qualquer nível da árvore: "estás concluído?",
"quantas atividades tens e quantas estão concluídas?", "há algo em atraso?",
"qual a tua percentagem?". Sem o Composite, o MotorProgresso tinha de saber
se estava a falar com uma atividade, com um tópico ou com a UC, e repetia a
lógica de agregação em cada sítio (era assim no Tópico 4, com o tópico
guardado como um inteiro em cada atividade).

Participantes (nomes do GoF entre parênteses)
---------------------------------------------
  ElementoRoteiro   (Component)  interface comum a folhas e grupos
  Atividade         (Leaf)       definida em atividades.py; as subclasses
                                 concretas continuam a ser criadas pelo
                                 Factory Method do Tópico 4
  GrupoRoteiro      (Composite)  guarda filhos e agrega as respostas deles
  Topico, RoteiroUC (Composite)  os dois níveis de grupo do roteiro
  MotorProgresso    (Client)     dominio.calcular_progresso(); trata a árvore
                                 só pela interface ElementoRoteiro

Opção de desenho: segui a variante "segura" quanto à gestão de filhos. Os
métodos adicionar() e remover() só existem em GrupoRoteiro, porque uma
atividade nunca tem filhos (Gamma et al., 1995, p. 167-168, "transparency
versus safety").
"""
from abc import ABC, abstractmethod
from datetime import date


class ElementoRoteiro(ABC):
    """Component: o que qualquer nó do roteiro sabe responder.

    `registos` é o dicionário de registos de um estudante (id da atividade ->
    registo); cada nó usa a parte que lhe interessa.
    """

    @property
    @abstractmethod
    def nome(self) -> str: ...

    @abstractmethod
    def contar_atividades(self) -> int: ...

    @abstractmethod
    def contar_concluidas(self, registos: dict) -> int: ...

    @abstractmethod
    def contar_em_atraso(self, registos: dict, hoje: date) -> int: ...

    @abstractmethod
    def prazo_final(self) -> date: ...

    @abstractmethod
    def folhas(self) -> list:
        """Todas as atividades abaixo deste nó (o próprio, se for folha)."""

    @abstractmethod
    def descrever(self, registos: dict | None = None, hoje: date | None = None) -> dict: ...

    # Operações definidas uma vez para folhas e grupos
    def concluido(self, registos: dict) -> bool:
        return self.contar_concluidas(registos) == self.contar_atividades()

    def percentagem(self, registos: dict) -> int:
        total = self.contar_atividades()
        return round(100 * self.contar_concluidas(registos) / total) if total else 0


class GrupoRoteiro(ElementoRoteiro):
    """Composite: guarda filhos (atividades ou outros grupos) e agrega-os."""

    tipo = "grupo"

    def __init__(self, nome: str):
        self._nome = nome
        self._filhos: list[ElementoRoteiro] = []

    @property
    def nome(self):
        return self._nome

    # gestão de filhos (só nos grupos: variante segura)
    def adicionar(self, elemento: ElementoRoteiro) -> "GrupoRoteiro":
        self._filhos.append(elemento)
        return self

    def remover(self, elemento: ElementoRoteiro) -> None:
        self._filhos.remove(elemento)

    @property
    def filhos(self) -> tuple:
        return tuple(self._filhos)

    # operações do Component, delegadas nos filhos
    def contar_atividades(self):
        return sum(f.contar_atividades() for f in self._filhos)

    def contar_concluidas(self, registos):
        return sum(f.contar_concluidas(registos) for f in self._filhos)

    def contar_em_atraso(self, registos, hoje):
        return sum(f.contar_em_atraso(registos, hoje) for f in self._filhos)

    def prazo_final(self):
        return max(f.prazo_final() for f in self._filhos)

    def folhas(self):
        return [a for f in self._filhos for a in f.folhas()]

    def descrever(self, registos=None, hoje=None):
        d = {"tipo": self.tipo, "nome": self.nome, "atividades": self.contar_atividades(),
             "prazo_final": self.prazo_final().isoformat()}
        if registos is not None:
            d["percentagem"] = self.percentagem(registos)
            d["concluido"] = self.concluido(registos)
            if hoje is not None:
                d["em_atraso"] = self.contar_em_atraso(registos, hoje)
        d["filhos"] = [f.descrever(registos, hoje) for f in self._filhos]
        return d


class Topico(GrupoRoteiro):
    tipo = "topico"

    def __init__(self, numero: int, nome: str | None = None):
        super().__init__(nome or f"Tópico {numero}")
        self.numero = numero


class RoteiroUC(GrupoRoteiro):
    tipo = "uc"

    def __init__(self, codigo: str, nome: str):
        super().__init__(nome)
        self.codigo = codigo

    def topicos(self) -> list:
        return [f for f in self.filhos if isinstance(f, Topico)]

    def descrever(self, registos=None, hoje=None):
        return {"uc_codigo": self.codigo, **super().descrever(registos, hoje)}
