import jieba

def segment_text(text: str) -> list[str]:
    return jieba.lcut(text)