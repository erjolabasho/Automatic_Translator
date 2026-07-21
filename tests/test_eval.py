import sacrebleu

def test_bleu_interface():
    hyp = ["Hello world"]
    ref = [["Hello world"]]
    bleu = sacrebleu.corpus_bleu(hyp, ref)
    assert bleu.score >= 0.0
