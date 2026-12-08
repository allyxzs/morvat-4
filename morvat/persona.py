"""Short, constructive Morvat commentary for severity summaries."""


def get_morvat_commentary(score: int) -> str:
    if score >= 70:
        return "A cripta rangeu: há riscos prioritários que merecem atenção antes do próximo deploy."
    if score >= 40:
        return "Encontrei sinais de entropia. A boa notícia: agora eles têm endereço e plano de correção."
    if score >= 15:
        return "Algumas sombras no código, mas nenhuma precisa continuar invisível."
    return "A autópsia encontrou uma base estável. Continue protegendo esse bom estado."
