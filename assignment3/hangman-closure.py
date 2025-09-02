#Task4
def make_hangman(secret_word):
    guesses = []

    def hangman_closure(letter):
        guesses.append(letter.lower())
        display = "".join([c if c.lower() in guesses else "_" for c in secret_word])
        print(display)

        all_guessed = all(c.lower() in guesses for c in secret_word)
        return all_guessed

    return hangman_closure

if __name__ == "__main__":
    secret = input("Enter the secret word: ").strip()
    print("\n" * 50)

    hangman = make_hangman(secret)

    while True:
        guess = input("Guess a letter: ").strip().lower()
        if not guess or len(guess) != 1:
            print("Please enter a single letter!")
            continue

        if hangman(guess):
            print("Congratulations! You guessed the word!")
            break
