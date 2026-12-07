from app.services.chapter_split_service import split_paragraphs, split_sentences

def test_split_sentences():
    paragraph = ["你好。再见！"]
    sentences = split_sentences(paragraph)
    assert sentences == [["你好。", "再见！"]]

def test_split_sentences_quotation():
    paragraph = ["他说：“我累了。明天再来吧。”"]
    sentences = split_sentences(paragraph)
    assert sentences == [["他说：“我累了。", "明天再来吧。”"]]

def test_split_sentences_ellipses():
    paragraph = ["真的吗...太好了！"]
    sentences = split_sentences(paragraph)
    assert sentences == [["真的吗...", "太好了！"]]

def test_split_sentences_dots():
    paragraph = ["真的吗……太好了！"]
    sentences = split_sentences(paragraph)
    assert sentences == [["真的吗……", "太好了！"]]

def test_split_sentences_consecutive_punctuation():
    paragraph = ["真的吗？！太好了！"]
    sentences = split_sentences(paragraph)
    assert sentences == [["真的吗？！", "太好了！"]]

def test_split_sentences_no_punctuation():
    paragraph = ["这是最后一句"]
    sentences = split_sentences(paragraph)
    assert sentences == [["这是最后一句"]]

def test_split_sentences_single_sentence():
    paragraph = ["你好。"]
    sentences = split_sentences(paragraph)
    assert sentences == [["你好。"]]

def test_split_paragraphs():
    assert split_paragraphs("第一段\n第二段") == ["第一段", "第二段"]

    assert split_paragraphs("第一段\n\n第二段") == ["第一段", "第二段"]

    assert split_paragraphs("") == []

    assert split_paragraphs("\n\n第一段\n\n第二段\n") == ["第一段", "第二段"]