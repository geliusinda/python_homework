#Task6

class TictactoeException(Exception):
    def __init__(self, message):
        self.message = message
        super().__init__(message)


class Board:
    valid_moves = [
        "upper left", "upper center", "upper right",
        "middle left", "center", "middle right",
        "lower left", "lower center", "lower right"
    ]

    def __init__(self):
        self.board_array = [[" "]*3 for _ in range(3)]
        self.turn = "X"
        self.last_move = None

    def __str__(self):
        board = self.board_array
        lines = []
        lines.append(f" {board[0][0]} | {board[0][1]} | {board[0][2]} \n")
        lines.append("-----------\n")
        lines.append(f" {board[1][0]} | {board[1][1]} | {board[1][2]} \n")
        lines.append("-----------\n")
        lines.append(f" {board[2][0]} | {board[2][1]} | {board[2][2]} \n")
        return "".join(lines)

    def move(self, move_str):
        if move_str not in Board.valid_moves:
            raise TictactoeException("That's not a valid move.")

        idx = Board.valid_moves.index(move_str)
        row = idx // 3
        col = idx % 3

        if self.board_array[row][col] != " ":
            raise TictactoeException("That spot is taken.")

        self.board_array[row][col] = self.turn
        self.last_move = move_str
        self.turn = "O" if self.turn == "X" else "X"

    def whats_next(self):
        b = self.board_array

        for r in b:
            if r[0] != " " and r[0] == r[1] == r[2]:
                return (True, f"{r[0]} has won")

        for c in range(3):
            if b[0][c] != " " and b[0][c] == b[1][c] == b[2][c]:
                return (True, f"{b[0][c]} has won")

        if b[1][1] != " ":
            if b[0][0] == b[1][1] == b[2][2]:
                return (True, f"{b[1][1]} has won")
            if b[0][2] == b[1][1] == b[2][0]:
                return (True, f"{b[1][1]} has won")

        if all(cell != " " for row in b for cell in row):
            return (True, "Cat's Game")

        return (False, f"{self.turn}'s turn")


if __name__ == "__main__":
    print("Tic Tac Toe")
    game = Board()
    print(game)

    while True:
        print(f"{game.turn}'s move")
        move = input("Your move: ").strip().lower()

        try:
            game.move(move)
        except TictactoeException as err:
            print("Oops:", err.message)
            continue

        print(game)

        done, info = game.whats_next()
        if done:
            print("Game over:", info)
            break
