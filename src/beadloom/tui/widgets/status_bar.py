# beadloom:service=tui
"""Status bar widget showing health metrics, watcher status, and last action."""

from __future__ import annotations

from rich.text import Text
from textual.widgets import Static

# Through the application facade, never `infrastructure` directly: the
# `tui-no-direct-infra` boundary is why `graph_reads` exists.
from beadloom.application.graph_reads import StaleCount

# Watcher status indicators
_WATCHER_ACTIVE = "\u25cf"  # filled circle
_WATCHER_INACTIVE = "\u25cb"  # empty circle

# Watcher state constants
WATCHER_OFF = "off"
WATCHER_WATCHING = "watching"
WATCHER_CHANGES = "changes"


def stale_pairs_phrase(count: int, *, not_read: str | None) -> str:
    """The stale-pair count, or ``stale pairs not read: <error>`` when the check read nothing.

    One sentence for the status bar and the ``s`` key's notification. A check that could
    not read the index counted nothing, so its count is not printed as zero (``beadloom-8rc9``).
    Computed: the count comes from `check_sync`, which the sync provider runs.
    """
    tally = StaleCount.of_pairs(count, recorded=False)
    if not_read is not None:
        return f"{tally.label} not read: {not_read}"
    return tally.phrase


class StatusBarWidget(Static):
    """Bottom status bar showing node/edge/doc/stale counts, watcher status, and last action.

    The edge count says how many of the edges come from tests (BDL-UX #371).

    Watcher states:
    - ``"watching"`` — watcher active, no pending changes (green).
    - ``"changes"`` — watcher detected file changes (yellow + count).
    - ``"off"`` — watcher disabled or watchfiles not installed (dim).

    The last action message auto-dismisses on next data refresh.
    """

    DEFAULT_CSS = """
    StatusBarWidget {
        width: 100%;
        height: 1;
        background: $surface;
        color: $text;
        padding: 0 1;
        dock: bottom;
    }
    """

    def __init__(self, *, widget_id: str | None = None) -> None:
        super().__init__(id=widget_id)
        self._node_count: int = 0
        self._edge_count: int = 0
        self._test_edge_count: int = 0
        self._doc_count: int = 0
        self._stale_count: int = 0
        self._stale_not_read: str | None = None
        self._watcher_active: bool = False
        self._watcher_state: str = WATCHER_OFF
        self._change_count: int = 0
        self._last_action: str = ""

    @property
    def last_action(self) -> str:
        """Read-only view of the current transient action message."""
        return self._last_action

    def render(self) -> Text:
        """Render the status bar as Rich Text."""
        text = Text()

        # Node/edge/doc counts
        text.append(f" {self._node_count} nodes", style="bold")
        # How many of the edges only tests import through, zero included: the bar is a
        # population, and a population names what it holds (BDL-UX #371).
        text.append(
            f"  {self._edge_count} edges, {self._test_edge_count} from tests", style="bold"
        )
        text.append(f"  {self._doc_count} docs", style="bold")

        # Stale count with color. It printed a bare "N stale" — a number with
        # nothing saying what it counted — while the notification beside it said
        # pairs (BDL-069 `beadloom-rqma.5`). Both now ask the same class for the
        # sentence.
        # A check that could not read the index says so where the count would stand.
        phrase = stale_pairs_phrase(self._stale_count, not_read=self._stale_not_read)
        unread_or_stale = self._stale_not_read is not None or self._stale_count > 0
        text.append(f"  {phrase}", style="bold red" if unread_or_stale else "green")

        # Separator
        text.append("  |  ")

        # Watcher status — three states
        if self._watcher_state == WATCHER_CHANGES:
            label = f"{_WATCHER_ACTIVE} changes detected ({self._change_count})"
            text.append(label, style="yellow")
        elif self._watcher_state == WATCHER_WATCHING:
            text.append(f"{_WATCHER_ACTIVE} watching", style="green")
        else:
            text.append(f"{_WATCHER_INACTIVE} watcher off", style="dim")

        # Last action message
        if self._last_action:
            text.append(f"  |  {self._last_action}", style="italic")

        return text

    def refresh_data(
        self,
        *,
        node_count: int = 0,
        edge_count: int = 0,
        test_edge_count: int = 0,
        doc_count: int = 0,
        stale_count: int = 0,
        stale_not_read: str | None = None,
    ) -> None:
        """Update count metrics and re-render.

        *stale_not_read* is the error the sync check could not read past, printed in place
        of the stale count. Clears any previous last action message.
        """
        self._node_count = node_count
        self._edge_count = edge_count
        self._test_edge_count = test_edge_count
        self._doc_count = doc_count
        self._stale_count = stale_count
        self._stale_not_read = stale_not_read
        self._last_action = ""
        self.refresh()

    def set_watcher_active(self, active: bool) -> None:
        """Update watcher status indicator.

        Sets the watcher state to ``"watching"`` (active=True) or
        ``"off"`` (active=False).  Also updates the legacy ``_watcher_active``
        flag for backward compatibility.
        """
        self._watcher_active = active
        self._watcher_state = WATCHER_WATCHING if active else WATCHER_OFF
        if not active:
            self._change_count = 0
        self.refresh()

    def set_changes_detected(self, count: int) -> None:
        """Signal that the watcher detected *count* changed files.

        Switches the watcher badge to yellow ``"changes detected (N)"``.
        """
        self._watcher_state = WATCHER_CHANGES
        self._change_count = count
        self._watcher_active = True
        self.refresh()

    def clear_changes(self) -> None:
        """Clear the changes badge and revert to ``"watching"`` state."""
        self._watcher_state = WATCHER_WATCHING
        self._change_count = 0
        self.refresh()

    def set_last_action(self, message: str) -> None:
        """Show a transient action message in the status bar."""
        self._last_action = message
        self.refresh()

    def show_notification(self, message: str, duration: float = 3.0) -> None:
        """Show a notification message that auto-dismisses after *duration* seconds.

        Parameters
        ----------
        message:
            The notification text to display.
        duration:
            Seconds before the notification auto-clears (default 3.0).
        """
        self._last_action = message
        self.refresh()
        self.set_timer(duration, self._clear_notification)

    def _clear_notification(self) -> None:
        """Clear the current notification message."""
        self._last_action = ""
        self.refresh()
