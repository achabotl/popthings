from unittest import TestCase
from unittest.mock import patch

import popthings


class TestTaskPaperImport(TestCase):
    def test_task_before_project(self):
        text = "- Trip @parallel(true) @autodone(false)\n\t- Pack"
        with self.assertRaisesRegex(ValueError, "TaskPaper project"):
            popthings.taskpaper_template_to_things_json(text)

    def test_one_line_task_explains_project_syntax_before_opening_things(self):
        with patch("popthings.get_document", return_value="- Book flights"):
            with patch("popthings.webbrowser.open") as open_url:
                with self.assertRaisesRegex(SystemExit, "TaskPaper project"):
                    popthings.cli()
                open_url.assert_not_called()

    def test_empty_template_does_not_open_things(self):
        for text in ("", " \n\t\n"):
            with (
                self.subTest(text=text),
                patch("popthings.webbrowser.open") as open_url,
            ):
                with self.assertRaisesRegex(ValueError, "TaskPaper project"):
                    popthings.taskpaper_to_things(text)
                open_url.assert_not_called()

    def test_blank_lines_keep_headings_and_tasks_in_their_project(self):
        text = (
            "\nTrip:\n"
            "\tPacking:\n"
            "\t\t- Boots\n"
            "\t\t\tCheck size\n\n"
            "\t\t- Jacket @due(2026-03-10)\n\n"
            "\tTravel:\n"
            "\t\t- Check in\n"
        )
        (project,) = popthings.taskpaper_template_to_things_json(text)
        items = project["attributes"]["items"]
        self.assertEqual(
            [item["type"] for item in items],
            ["heading", "to-do", "to-do", "heading", "to-do"],
        )
        self.assertEqual(items[1]["attributes"]["notes"].strip(), "Check size")
        self.assertEqual(items[2]["attributes"]["deadline"], "2026-03-10")

    def test_blank_line_does_not_break_a_checklist(self):
        text = "Trip:\n\t- Pack\n\t\t- Boots\n\n\t\t- Jacket"
        (project,) = popthings.taskpaper_template_to_things_json(text)
        (task,) = project["attributes"]["items"]
        entries = task["attributes"]["checklist-items"]
        self.assertEqual(
            [e["attributes"]["title"] for e in entries], ["Boots", "Jacket"]
        )

    def test_single_line_project_needs_no_placeholders(self):
        self.assertEqual(popthings.find_and_replace_placeholders("Trip:"), "Trip:")

    def test_blank_line_preserves_note_paragraphs(self):
        text = "Trip:\n\tFirst paragraph\n\n\tSecond paragraph"
        (project,) = popthings.taskpaper_template_to_things_json(text)
        self.assertEqual(
            project["attributes"]["notes"], "First paragraph\n\nSecond paragraph"
        )
