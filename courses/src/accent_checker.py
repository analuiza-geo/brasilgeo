"""
Verificador de acentua\u00e7\u00e3o para portugu\u00eas brasileiro.

Cont\u00e9m um dicion\u00e1rio abrangente de erros comuns de acentua\u00e7\u00e3o em PT-BR,
com m\u00e9todos para detec\u00e7\u00e3o e corre\u00e7\u00e3o autom\u00e1tica.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class AccentIssue:
    """Representa um problema de acentua\u00e7\u00e3o encontrado no texto."""

    word: str
    suggestion: str
    position: int
    context: str


class AccentChecker:
    """
    Verificador de acentua\u00e7\u00e3o PT-BR com dicion\u00e1rio de mapeamentos.

    Detecta palavras sem acento (ou com acento incorreto) e sugere
    a grafia correta conforme o acordo ortogr\u00e1fico vigente.
    """

    # Dicion\u00e1rio de mapeamentos: forma incorreta (sem acento) -> forma correta
    ACCENT_MAP: dict[str, str] = {
        # Substantivos e formas nominais terminadas em -\u00e7\u00e3o
        "acao": "a\u00e7\u00e3o",
        "atuacao": "atua\u00e7\u00e3o",
        "aplicacao": "aplica\u00e7\u00e3o",
        "automacao": "automa\u00e7\u00e3o",
        "avaliacao": "avalia\u00e7\u00e3o",
        "citacao": "cita\u00e7\u00e3o",
        "classificacao": "classifica\u00e7\u00e3o",
        "colaboracao": "colabora\u00e7\u00e3o",
        "comunicacao": "comunica\u00e7\u00e3o",
        "configuracao": "configura\u00e7\u00e3o",
        "confirmacao": "confirma\u00e7\u00e3o",
        "construcao": "constru\u00e7\u00e3o",
        "contribuicao": "contribui\u00e7\u00e3o",
        "criacao": "cria\u00e7\u00e3o",
        "definicao": "defini\u00e7\u00e3o",
        "descricao": "descri\u00e7\u00e3o",
        "documentacao": "documenta\u00e7\u00e3o",
        "educacao": "educa\u00e7\u00e3o",
        "execucao": "execu\u00e7\u00e3o",
        "explicacao": "explica\u00e7\u00e3o",
        "geracao": "gera\u00e7\u00e3o",
        "graduacao": "gradua\u00e7\u00e3o",
        "identificacao": "identifica\u00e7\u00e3o",
        "implementacao": "implementa\u00e7\u00e3o",
        "informacao": "informa\u00e7\u00e3o",
        "inovacao": "inova\u00e7\u00e3o",
        "integracao": "integra\u00e7\u00e3o",
        "introducao": "introdu\u00e7\u00e3o",
        "investigacao": "investiga\u00e7\u00e3o",
        "medicao": "medi\u00e7\u00e3o",
        "migracao": "migra\u00e7\u00e3o",
        "moderacao": "modera\u00e7\u00e3o",
        "motivacao": "motiva\u00e7\u00e3o",
        "navegacao": "navega\u00e7\u00e3o",
        "normalizacao": "normaliza\u00e7\u00e3o",
        "notificacao": "notifica\u00e7\u00e3o",
        "observacao": "observa\u00e7\u00e3o",
        "operacao": "opera\u00e7\u00e3o",
        "optimizacao": "otimiza\u00e7\u00e3o",
        "organizacao": "organiza\u00e7\u00e3o",
        "orientacao": "orienta\u00e7\u00e3o",
        "otimizacao": "otimiza\u00e7\u00e3o",
        "padronizacao": "padroniza\u00e7\u00e3o",
        "participacao": "participa\u00e7\u00e3o",
        "populacao": "popula\u00e7\u00e3o",
        "preparacao": "prepara\u00e7\u00e3o",
        "producao": "produ\u00e7\u00e3o",
        "programacao": "programa\u00e7\u00e3o",
        "publicacao": "publica\u00e7\u00e3o",
        "recomendacao": "recomenda\u00e7\u00e3o",
        "regulamentacao": "regulamenta\u00e7\u00e3o",
        "relacao": "rela\u00e7\u00e3o",
        "replicacao": "replica\u00e7\u00e3o",
        "representacao": "representa\u00e7\u00e3o",
        "resolucao": "resolu\u00e7\u00e3o",
        "validacao": "valida\u00e7\u00e3o",
        "verificacao": "verifica\u00e7\u00e3o",
        "visualizacao": "visualiza\u00e7\u00e3o",
        "compilacao": "compila\u00e7\u00e3o",
        "computacao": "computa\u00e7\u00e3o",
        # Substantivos terminados em -\u00e7\u00f5es (plural)
        "acoes": "a\u00e7\u00f5es",
        "citacoes": "cita\u00e7\u00f5es",
        "informacoes": "informa\u00e7\u00f5es",
        "operacoes": "opera\u00e7\u00f5es",
        "publicacoes": "publica\u00e7\u00f5es",
        "relacoes": "rela\u00e7\u00f5es",
        "solucoes": "solu\u00e7\u00f5es",
        "coracoes": "cora\u00e7\u00f5es",
        # Palavras com acento agudo em vogal t\u00f4nica
        "analise": "an\u00e1lise",
        "area": "\u00e1rea",
        "arvore": "\u00e1rvore",
        "basico": "b\u00e1sico",
        "codigo": "c\u00f3digo",
        "conteudo": "conte\u00fado",
        "credito": "cr\u00e9dito",
        "deposito": "dep\u00f3sito",
        "duvida": "d\u00favida",
        "especifico": "espec\u00edfico",
        "estrategia": "estrat\u00e9gia",
        "fabrica": "f\u00e1brica",
        "fenomeno": "fen\u00f4meno",
        "genero": "g\u00eanero",
        "grafico": "gr\u00e1fico",
        "historico": "hist\u00f3rico",
        "horario": "hor\u00e1rio",
        "indice": "\u00edndice",
        "logica": "l\u00f3gica",
        "metodo": "m\u00e9todo",
        "metricas": "m\u00e9tricas",
        "modulo": "m\u00f3dulo",
        "necessario": "necess\u00e1rio",
        "numero": "n\u00famero",
        "obrigatorio": "obrigat\u00f3rio",
        "orgao": "\u00f3rg\u00e3o",
        "pagina": "p\u00e1gina",
        "parametro": "par\u00e2metro",
        "pedagogico": "pedag\u00f3gico",
        "periodo": "per\u00edodo",
        "politica": "pol\u00edtica",
        "pratica": "pr\u00e1tica",
        "proximo": "pr\u00f3ximo",
        "publico": "p\u00fablico",
        "rapido": "r\u00e1pido",
        "relatorio": "relat\u00f3rio",
        "serie": "s\u00e9rie",
        "simbolo": "s\u00edmbolo",
        "sintetico": "sint\u00e9tico",
        "sistematico": "sistem\u00e1tico",
        "tecnica": "t\u00e9cnica",
        "tecnico": "t\u00e9cnico",
        "titulo": "t\u00edtulo",
        "topico": "t\u00f3pico",
        "unico": "\u00fanico",
        "util": "\u00fatil",
        "valido": "v\u00e1lido",
        # Palavras com acento em -\u00e2ncia/-\u00eancia
        "audiencia": "audi\u00eancia",
        "ciencia": "ci\u00eancia",
        "competencia": "compet\u00eancia",
        "consistencia": "consist\u00eancia",
        "dependencia": "depend\u00eancia",
        "eficiencia": "efici\u00eancia",
        "emergencia": "emerg\u00eancia",
        "essencia": "ess\u00eancia",
        "evidencia": "evid\u00eancia",
        "experiencia": "experi\u00eancia",
        "frequencia": "frequ\u00eancia",
        "gerencia": "ger\u00eancia",
        "influencia": "influ\u00eancia",
        "inteligencia": "intelig\u00eancia",
        "ocorrencia": "ocorr\u00eancia",
        "permanencia": "perman\u00eancia",
        "preferencia": "prefer\u00eancia",
        "presenca": "presen\u00e7a",
        "referencia": "refer\u00eancia",
        "residencia": "resid\u00eancia",
        "sequencia": "sequ\u00eancia",
        "tendencia": "tend\u00eancia",
        "transparencia": "transpar\u00eancia",
        "urgencia": "urg\u00eancia",
        "vivencia": "viv\u00eancia",
        # Palavras com til
        "alemao": "alem\u00e3o",
        "cidadao": "cidad\u00e3o",
        "entao": "ent\u00e3o",
        "gestao": "gest\u00e3o",
        "irmao": "irm\u00e3o",
        "mao": "m\u00e3o",
        "nao": "n\u00e3o",
        "opiniao": "opini\u00e3o",
        "padrao": "padr\u00e3o",
        "pao": "p\u00e3o",
        "razao": "raz\u00e3o",
        "regiao": "regi\u00e3o",
        "sao": "s\u00e3o",
        "sessao": "sess\u00e3o",
        "versao": "vers\u00e3o",
        # Formas proparox\u00edtonas
        "analoga": "an\u00e1loga",
        "autonomo": "aut\u00f4nomo",
        "benemerito": "benem\u00e9rito",
        "calculo": "c\u00e1lculo",
        "catalogo": "cat\u00e1logo",
        "cerebro": "c\u00e9rebro",
        "clausula": "cl\u00e1usula",
        "curriculo": "curr\u00edculo",
        "diagnostico": "diagn\u00f3stico",
        "economico": "econ\u00f4mico",
        "exercicio": "exerc\u00edcio",
        "matematica": "matem\u00e1tica",
        "mecanico": "mec\u00e2nico",
        "minimo": "m\u00ednimo",
        "obstaculo": "obst\u00e1culo",
        "penultimo": "pen\u00faltimo",
        "quilometro": "quil\u00f4metro",
        "silaba": "s\u00edlaba",
        "solido": "s\u00f3lido",
        "termometro": "term\u00f4metro",
        "veiculo": "ve\u00edculo",
        # Verbos e palavras funcionais comuns
        "e": "\u00e9",
        "esta": "est\u00e1",
        "ja": "j\u00e1",
        "sera": "ser\u00e1",
        "tambem": "tamb\u00e9m",
        "ate": "at\u00e9",
        "alem": "al\u00e9m",
        "porem": "por\u00e9m",
        "voce": "voc\u00ea",
        "nos": "n\u00f3s",
        "so": "s\u00f3",
        "pos": "p\u00f3s",
        "pre": "pr\u00e9",
        "tres": "tr\u00eas",
        "apos": "ap\u00f3s",
        "atras": "atr\u00e1s",
        "atraves": "atrav\u00e9s",
        "facil": "f\u00e1cil",
        "dificil": "dif\u00edcil",
        "possivel": "poss\u00edvel",
        "disponivel": "dispon\u00edvel",
        "responsavel": "respons\u00e1vel",
        "compativel": "compat\u00edvel",
        "acessivel": "acess\u00edvel",
        "sustentavel": "sustent\u00e1vel",
        "variavel": "vari\u00e1vel",
        "notavel": "not\u00e1vel",
        "favoravel": "favor\u00e1vel",
        "amigavel": "amig\u00e1vel",
        "consideravel": "consider\u00e1vel",
        "estavel": "est\u00e1vel",
        "confiavel": "confi\u00e1vel",
        # Palavras frequentes em tecnologia e GEO
        "automatico": "autom\u00e1tico",
        "binario": "bin\u00e1rio",
        "estatistica": "estat\u00edstica",
        "semantico": "sem\u00e2ntico",
        "sintatico": "sint\u00e1tico",
        "otimo": "\u00f3timo",
        "maximo": "m\u00e1ximo",
        "continuo": "cont\u00ednuo",
        "heterogeneo": "heterog\u00eaneo",
        "homogeneo": "homog\u00eaneo",
        "instantaneo": "instant\u00e2neo",
        "simultaneo": "simult\u00e2neo",
    }

    def __init__(self) -> None:
        """Inicializa o verificador de acentua\u00e7\u00e3o."""
        # \u00cdndice reverso: forma correta -> True (para verifica\u00e7\u00e3o r\u00e1pida)
        self._correct_forms: set[str] = set(self.ACCENT_MAP.values())
        # Compilar padr\u00e3o para divis\u00e3o de palavras
        self._word_pattern = re.compile(r"\b[a-zA-Z\u00C0-\u00FF]+\b")

    def check(self, text: str) -> list[AccentIssue]:
        """
        Verifica o texto em busca de problemas de acentua\u00e7\u00e3o.

        Percorre cada palavra do texto e compara com o dicion\u00e1rio de
        mapeamentos. Retorna uma lista de problemas encontrados.

        Args:
            text: Texto em portugu\u00eas brasileiro a ser verificado.

        Returns:
            Lista de ``AccentIssue`` com os problemas encontrados.
        """
        issues: list[AccentIssue] = []

        for match in self._word_pattern.finditer(text):
            word = match.group()
            lower_word = word.lower()

            if lower_word in self.ACCENT_MAP:
                suggestion = self.ACCENT_MAP[lower_word]
                # N\u00e3o reportar se a palavra j\u00e1 est\u00e1 na forma correta
                if lower_word == suggestion:
                    continue

                position = match.start()
                # Extrair contexto: 30 caracteres ao redor da palavra
                ctx_start = max(0, position - 30)
                ctx_end = min(len(text), position + len(word) + 30)
                context = text[ctx_start:ctx_end]

                issues.append(
                    AccentIssue(
                        word=word,
                        suggestion=suggestion,
                        position=position,
                        context=context,
                    )
                )

        return issues

    def fix(self, text: str) -> str:
        """
        Corrige automaticamente problemas de acentua\u00e7\u00e3o no texto.

        Substitui todas as ocorr\u00eancias de palavras sem acento pelas
        vers\u00f5es corretamente acentuadas, preservando capitaliza\u00e7\u00e3o.

        Args:
            text: Texto em portugu\u00eas brasileiro a ser corrigido.

        Returns:
            Texto com acentua\u00e7\u00e3o corrigida.
        """

        def _replace_match(match: re.Match) -> str:
            word = match.group()
            lower_word = word.lower()

            if lower_word in self.ACCENT_MAP:
                suggestion = self.ACCENT_MAP[lower_word]
                if lower_word == suggestion:
                    return word

                # Preservar capitaliza\u00e7\u00e3o original
                if word.isupper():
                    return suggestion.upper()
                elif word[0].isupper():
                    return suggestion[0].upper() + suggestion[1:]
                else:
                    return suggestion

            return word

        return self._word_pattern.sub(_replace_match, text)
