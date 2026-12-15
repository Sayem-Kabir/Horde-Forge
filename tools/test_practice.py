"""Local fixture checks for the one-off rehearsal helpers."""
import tempfile
import unittest
from pathlib import Path

from examples.practice_snapshot import FILES, MAX_PACKET, pack, unpack
from tools.practice_transfer import forward


class TransferTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.sender = self.root / "seats/generator_a"
        self.receiver = self.root / "seats/discriminator_a"
        for folder in (self.sender, self.receiver):
            folder.mkdir(parents=True)
        for filename in FILES:
            (self.sender / filename).write_bytes(b"# " + filename.encode())
        self.digest, self.packet = pack(self.sender)

    def test_round_trip_and_replay(self):
        self.assertFalse(forward(self.root, 1))
        name = "candidate-1.txt"
        (self.sender / name).write_text(self.digest + "\n" + self.packet)
        self.assertTrue(forward(self.root, 1))
        received = (self.receiver / name).read_bytes()
        self.assertEqual(received, (self.root / "practice-01" / name).read_bytes())
        extracted = unpack(self.receiver, *received.decode().splitlines())
        for filename in FILES:
            self.assertEqual((extracted / filename).read_bytes(), (self.sender / filename).read_bytes())
        with self.assertRaises(FileExistsError):
            forward(self.root, 1)
        with self.assertRaises(FileExistsError):
            unpack(self.receiver, self.digest, self.packet)

    def test_invalid_packet(self):
        with self.assertRaises(ValueError):
            unpack(self.receiver, "0" * 64, self.packet)
        with self.assertRaises(ValueError):
            unpack(self.receiver, self.digest, "A" * (MAX_PACKET + 1))
        (self.sender / "candidate-1.txt").write_text("0" * 64 + "\n" + self.packet)
        with self.assertRaises(ValueError):
            forward(self.root, 1)
        self.assertFalse(any(self.receiver.iterdir()))

    def test_separate_run(self):
        (self.sender / "candidate-1.txt").write_text("stale")
        self.assertFalse(forward(self.root, 1, "02"))
        name = "p02-candidate-1.txt"
        (self.sender / name).write_text(self.digest + "\n" + self.packet)
        self.assertTrue(forward(self.root, 1, "02"))
        self.assertTrue((self.root / "practice-02" / name).is_file())
        self.assertFalse((self.root / "practice-01").exists())
