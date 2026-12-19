import sys
import unittest
from contextlib import asynccontextmanager
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


@asynccontextmanager
async def client():
    server = Path(__file__).resolve().parents[1] / "notes_server.py"
    params = StdioServerParameters(command=sys.executable, args=[str(server)])
    async with stdio_client(params) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            yield session


class NotesStdioTest(unittest.IsolatedAsyncioTestCase):
    async def call(self, session, name, **args):
        result = await session.call_tool(name, args)
        self.assertFalse(result.isError, result)
        return result.content[0].text

    async def test_duplicate_titles_cannot_hide_or_delete_multiple_notes(self):
        async with client() as session:
            await self.call(session, "add_note", title="Straße", content="Keep this")
            duplicate = await self.call(session, "add_note", title="  STRASSE ", content="Other")
            self.assertIn("already exists", duplicate)
            note = await self.call(session, "get_note_by_title", title=" strasse ")
            self.assertIn("Keep this", note)
            self.assertNotIn("Other", await self.call(session, "list_notes"))
            self.assertIn("deleted", await self.call(session, "delete_note", title="STRAẞE"))
            self.assertEqual(await self.call(session, "list_notes"), "No notes found.")

    async def test_blank_titles_are_rejected_by_every_title_operation(self):
        async with client() as session:
            for tool, args in (
                ("add_note", {"content": "Body"}),
                ("get_note_by_title", {}),
                ("update_note", {"content": "Body"}),
                ("delete_note", {}),
            ):
                self.assertIn("cannot be blank", await self.call(session, tool, title=" \t ", **args))
            self.assertEqual(await self.call(session, "list_notes"), "No notes found.")

    async def test_edit_preserves_title_and_order_without_creating_a_new_note(self):
        async with client() as session:
            await self.call(session, "add_note", title="  First Note  ", content="Old")
            await self.call(session, "add_note", title="Second", content="Unchanged")
            self.assertIn("updated", await self.call(session, "update_note", title="first note", content="New"))
            self.assertIn("not found", await self.call(session, "update_note", title="Missing", content="No"))
            listed = await self.call(session, "list_notes")
            self.assertEqual(listed, "Current Notes:\n\n1. First Note\n   New\n\n2. Second\n   Unchanged")

    async def test_notes_remain_session_local(self):
        async with client() as session:
            await self.call(session, "add_note", title="Temporary", content="Only here")
        async with client() as session:
            self.assertEqual(await self.call(session, "list_notes"), "No notes found.")
