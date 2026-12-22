import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from mergenthaler import __main__ as cli


class CliPathTests(unittest.TestCase):
    def test_locations_are_paths_in_every_subcommand(self):
        for command in ("test", "build", "serve"):
            with self.subTest(command=command):
                args = cli._parse_args([command, "--location", "my feed/posts.mgfeed"])
                self.assertEqual(args.location, Path("my feed/posts.mgfeed"))

    def test_output_is_a_path_and_server_values_keep_their_types(self):
        build_args = cli._parse_args(["build", "-o", "site pages", "--nodelete"])
        self.assertEqual(build_args.output, Path("site pages"))
        self.assertTrue(build_args.nodelete)
        serve_args = cli._parse_args(["serve", "--host", "localhost", "-p", "9000"])
        self.assertEqual(serve_args.host, "localhost")
        self.assertEqual(serve_args.port, 9000)

    def test_omitted_and_empty_paths_keep_the_old_build_defaults(self):
        for options in ([], ["-l", "", "-o", ""]):
            with (
                self.subTest(options=options),
                patch.object(sys, "argv", ["mg", "build", *options]),
                patch.object(cli, "Feed") as feed,
                patch.object(cli, "build", autospec=True) as build,
            ):
                cli.main()
                feed.parse.assert_called_once_with(Path.cwd())
                build.assert_called_once_with(feed.parse.return_value, Path.cwd() / "output", False)

    def test_given_paths_are_passed_to_the_stubbed_builder(self):
        with (
            patch.object(sys, "argv", ["mg", "build", "-l", "my feed", "-o", "my site"]),
            patch.object(cli, "Feed") as feed,
            patch.object(cli, "build", autospec=True) as build,
        ):
            cli.main()
            feed.parse.assert_called_once_with(Path("my feed"))
            build.assert_called_once_with(feed.parse.return_value, Path("my site"), False)
