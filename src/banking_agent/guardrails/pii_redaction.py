from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_anonymizer import AnonymizerEngine

PATTERNS = {
    "EMAIL": r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+",
    "CARD": r"\b\d(?:[ -]?\d){12,15}\b",
    "PHONE": r"(?<!\w)(?:\+91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)",
    "AADHAAR": r"\b\d{4}[ -]?\d{4}[ -]?\d{4}\b",
    "PAN": r"\b[A-Z]{5}\d{4}[A-Z]\b",
}

nlp_engine = NlpEngineProvider(nlp_configuration={
    "nlp_engine_name": "spacy",
    "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}],
}).create_engine()

analyzer = AnalyzerEngine(nlp_engine=nlp_engine, supported_languages=["en"])
for label, regex in PATTERNS.items():
    analyzer.registry.add_recognizer(PatternRecognizer(
        supported_entity=label, patterns=[Pattern(label, regex, 1.0)]))

anonymizer = AnonymizerEngine()


def redact(text: str) -> str:
    findings = analyzer.analyze(text=text, language="en",
                                entities=[*PATTERNS, "PERSON"])
    return anonymizer.anonymize(text=text, analyzer_results=findings).text