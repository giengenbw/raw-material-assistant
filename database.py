"""Safe structured logging with basic secret redaction."""
import logging, re
class SecretRedactionFilter(logging.Filter):
    patterns=(re.compile(r"(?i)(token|password|secret)\s*[=:]\s*[^\s,]+"),)
    def filter(self, record: logging.LogRecord) -> bool:
        text=record.getMessage()
        for pattern in self.patterns: text=pattern.sub(r"\1=[REDACTED]", text)
        record.msg=text; record.args=()
        return True
def configure_logging(level: str="INFO") -> None:
    handler=logging.StreamHandler(); handler.addFilter(SecretRedactionFilter())
    logging.basicConfig(level=level, handlers=[handler], format='%(asctime)s %(levelname)s %(name)s %(message)s', force=True)
