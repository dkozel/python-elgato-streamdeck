import sys
import signal
import atexit
import weakref

# Global registry of open StreamDeck devices using weak references
# to avoid preventing garbage collection
_open_decks = weakref.WeakSet()

_signal_handlers_installed = False

def _cleanup_all_decks(signum=None, frame=None):
    for deck in list(_open_decks):
        try:
            if deck.is_open():
                try:
                    deck.reset()
                except Exception:
                    pass
                try:
                    deck.close()
                except Exception:
                    pass
        except Exception:
            pass

    if signum is not None:
        sys.exit(0)

def _install_signal_handlers():
    global _signal_handlers_installed

    if _signal_handlers_installed:
        return

    try:
        signal.signal(signal.SIGINT, _cleanup_all_decks)
        signal.signal(signal.SIGTERM, _cleanup_all_decks)

        atexit.register(_cleanup_all_decks)

        _signal_handlers_installed = True
    except Exception:
        pass

def _register_deck(deck):
    _install_signal_handlers()
    _open_decks.add(deck)

def _unregister_deck(deck):
    _open_decks.discard(deck)
