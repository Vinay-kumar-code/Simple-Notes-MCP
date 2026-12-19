from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Simple Notes")

# A normalized title identifies one note. The dict preserves insertion order.
notes: dict[str, tuple[str, str]] = {}


def _title_key(title: str) -> str:
    return title.strip().casefold()


@mcp.tool()
def add_note(title: str, content: str) -> str:
    """Add a note with a unique, nonblank title and the given body text."""
    key = _title_key(title)
    if not key:
        return "Note title cannot be blank."
    if key in notes:
        return f"Note '{notes[key][0]}' already exists. Use update_note to edit it."

    display_title = title.strip()
    notes[key] = (display_title, content)
    return f"Note '{display_title}' added successfully."


@mcp.tool()
def list_notes() -> str:
    """Retrieve all notes currently stored in memory, in insertion order."""
    if not notes:
        return "No notes found."

    entries = (
        f"{index}. {title}\n   {content}"
        for index, (title, content) in enumerate(notes.values(), 1)
    )
    return "Current Notes:\n\n" + "\n\n".join(entries)


@mcp.tool()
def get_note_by_title(title: str) -> str:
    """Find one note by title, ignoring case and surrounding whitespace."""
    key = _title_key(title)
    if not key:
        return "Note title cannot be blank."
    if key not in notes:
        return f"No note found with title '{title.strip()}'"

    display_title, content = notes[key]
    return f"Found note:\nTitle: {display_title}\nContent: {content}"


@mcp.tool()
def update_note(title: str, content: str) -> str:
    """Replace the body of an existing note without changing its title or order."""
    key = _title_key(title)
    if not key:
        return "Note title cannot be blank."
    if key not in notes:
        return f"Note '{title.strip()}' not found."

    display_title, _ = notes[key]
    notes[key] = (display_title, content)
    return f"Note '{display_title}' updated."


@mcp.tool()
def delete_note(title: str) -> str:
    """Delete one note by title, ignoring case and surrounding whitespace."""
    key = _title_key(title)
    if not key:
        return "Note title cannot be blank."
    if key not in notes:
        return f"Note '{title.strip()}' not found."

    display_title, _ = notes.pop(key)
    return f"Note '{display_title}' deleted."


if __name__ == "__main__":
    mcp.run()
