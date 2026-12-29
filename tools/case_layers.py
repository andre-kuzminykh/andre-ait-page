"""Запись слоёв кейсов (tools/cases/{en,flow,num,nuance}/<подсегмент>.json) — по одному писателю за раз и подменой файла (FR-SITE354).

Тексты вычитывают несколько помощников сразу, каждый — свой подсегмент, а сборка тем временем ставит отпечатки во все слои подряд. Без
замка отпечаток вернул бы на место текст, прочитанный до чужой правки, — правка исчезла бы молча. Всю сборку под этим же замком делает
tools/cases/kit/rebuild.sh.
"""
import contextlib, os

try:
    import fcntl
except ImportError:   # Windows: параллельных помощников там нет
    fcntl = None

LOCK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cases', 'kit', 'work', '.lock')   # папка — в .gitignore


_held = False


@contextlib.contextmanager
def locked():
    global _held
    if fcntl is None or _held or os.environ.get('LAYERS_LOCKED'):   # замок уже наш: его держит вызвавший код или rebuild.sh
        yield
        return
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    with open(LOCK, 'a') as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        _held = True
        try:
            yield
        finally:
            _held = False


def write(path, text):
    """Подменой: тот, кто читает слой в эту секунду, видит его целиком — прежним или новым. Не поменялся — не трогаем."""
    if os.path.exists(path) and open(path, encoding='utf-8').read() == text:
        return
    with open(path + '.new', 'w', encoding='utf-8') as fh:
        fh.write(text)
    os.replace(path + '.new', path)
