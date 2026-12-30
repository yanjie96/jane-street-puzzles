"""Tests for the September 2014 "Superflip" solution."""

import unittest

import solution


class SuperflipTest(unittest.TestCase):
    def test_twelve_edge_pieces(self):
        pairs = solution.edge_slot_pairs()
        self.assertEqual(len(pairs), 12)
        # Every edge slot is used exactly once: 24 edge stickers.
        slots = [slot for pair in pairs for slot in pair]
        self.assertEqual(len(slots), 24)
        self.assertEqual(len(set(slots)), 24)

    def test_corners_and_centres_do_not_move(self):
        flipped = solution.superflip()
        for face, grid in zip(solution.FACES, flipped):
            for row in range(3):
                for col in range(3):
                    is_edge = (row == 1) != (col == 1)
                    if not is_edge:
                        self.assertEqual(grid[row][col], face.rows[row][col])

    def test_every_edge_sticker_changes_face(self):
        flipped = solution.superflip()
        for pair in solution.edge_slot_pairs():
            (face_a, _, _), (face_b, _, _) = pair
            self.assertNotEqual(face_a, face_b)
        # No letter is created or destroyed.
        before = sorted(
            letter for face in solution.FACES for row in face.rows for letter in row
        )
        after = sorted(
            letter for grid in flipped for row in grid for letter in row
        )
        self.assertEqual(before, after)

    def test_superflip_is_its_own_inverse(self):
        # Flipping every edge twice restores the printed letters.  Model
        # the flipped cube as new faces with the same geometry and flip
        # it again.
        flipped = solution.superflip()
        flipped_faces = tuple(
            solution.Face(
                face.name,
                face.normal,
                face.right,
                face.up,
                tuple("".join(row) for row in grid),
            )
            for face, grid in zip(solution.FACES, flipped)
        )
        restored = solution.superflip(flipped_faces)
        for face, grid in zip(solution.FACES, restored):
            self.assertEqual(
                ["".join(row) for row in grid], list(face.rows)
            )

    def test_decoded_question(self):
        self.assertEqual(
            solution.decode(),
            "WHATISTHENUMBEROFSTICKERSONARUBIKSCUBECUBEDTHENSQUARED",
        )

    def test_answer(self):
        decoded, answer = solution.solve()
        self.assertTrue(decoded.startswith("WHATISTHE"))
        # 54 stickers, cubed then squared.
        self.assertEqual(answer, (54**3) ** 2)
        self.assertEqual(answer, 24794911296)


if __name__ == "__main__":
    unittest.main()
