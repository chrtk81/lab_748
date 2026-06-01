import copy
import re

class SentenceError(Exception):
    def __init__(self, situation_code, received_type):
        self.situation_code = situation_code
        self.received_type = received_type.__name__
        message = self._generate_message()
        super().__init__(message)

    def _generate_message(self):
        if self.situation_code == 'setitem':
            return (f"[SentenceError]: Спроба змінити слово невдала! "
                    f"Очікувався рядковий літерал (str), але отримано екземпляр класу '{self.received_type}'.")
        elif self.situation_code == 'add':
            return (f"[SentenceError]: Неприпустима операція '+' (додавання)! "
                    f"Правий операнд не може бути класу '{self.received_type}'. Дозволено лише Sentence або str.")
        elif self.situation_code == 'sub':
            return (f"[SentenceError]: Неприпустима операція '-' (віднімання)! "
                    f"Правий операнд не може бути класу '{self.received_type}'. Дозволено лише Sentence або str.")
        else:
            return f"[SentenceError]: Сталася невідома помилка пов'язана з типом: '{self.received_type}'."

class Sentence:
    def __init__(self, words=None):
        if isinstance(words, Sentence):
            self.words = copy.deepcopy(words.words)
        elif isinstance(words, list):
            self.words = list(words)
        elif isinstance(words, str):
            self.words = words.strip().split() if words.strip() else []
        else:
            self.words = []

    def __str__(self):
        return f"Sentence(Кількість слів: {len(self.words)}, Слова: {self.words})"
    def __len__(self):
        return len(self.words)
    def __getitem__(self, index):
        return self.words[index]
    def __setitem__(self, index, value):
        if not isinstance(value, str):
            raise SentenceError('setitem', type(value))
        self.words[index] = value
    def __contains__(self, word):
        return word in self.words

    def __add__(self, other):
        if not isinstance(other, (Sentence, str)):
            raise SentenceError('add', type(other))
        new_sentence = Sentence(self)
        if isinstance(other, Sentence):
            new_sentence.words.extend(other.words)
        elif isinstance(other, str):
            new_sentence.words.append(other)
        return new_sentence

    def __sub__(self, other):
        if not isinstance(other, (Sentence, str)):
            raise SentenceError('sub', type(other))
        new_sentence = Sentence(self)
        if isinstance(other, Sentence):
            new_sentence.words = [w for w in new_sentence.words if w not in other.words]
        elif isinstance(other, str):
            new_sentence.words = [w for w in new_sentence.words if w != other]
        return new_sentence

    def to_plain_string(self):
        return " ".join(self.words)

def process_text_file(input_filename, output_filename, word_to_replace, replacement_word, word_to_delete):
    total_words_count = 0
    processed_sentences = []
    try:
        with open(input_filename, 'r', encoding='utf-8') as f:
            text = f.read()
        raw_sentences = re.split(r'(?<=[.!?])\s+', text.strip())

        for raw_st in raw_sentences:
            if not raw_st:
                continue
            ending_match = re.search(r'[.!?]+$', raw_st)
            ending = ending_match.group(0) if ending_match else ""
            clean_text = re.sub(r'[.!?]+$', '', raw_st)
            try:
                sentence = Sentence(clean_text)
                for i in range(len(sentence)):
                    if sentence[i] == word_to_replace:
                        sentence[i] = replacement_word
                if word_to_delete in sentence:
                    sentence = sentence - word_to_delete
                total_words_count += len(sentence)
                processed_sentences.append(sentence.to_plain_string() + ending)
                print(sentence)
            except SentenceError as e:
                print(f"Помилка при обробці конкретного речення: {e}")
                processed_sentences.append(raw_st)

            sentence = Sentence(clean_text)
            for i in range(len(sentence)):
                if sentence[i] == word_to_replace:
                    sentence[i] = replacement_word
            if word_to_delete in sentence:
                sentence = sentence - word_to_delete
            total_words_count += len(sentence)
            processed_sentences.append(sentence.to_plain_string() + ending)
            print(sentence)

        final_text = " ".join(processed_sentences)
        with open(output_filename, 'w', encoding='utf-8') as f:
            f.write(final_text)

        print(f"Загальна кількість слів у відкоригованому тексті: {total_words_count}")
        print(f"Результат збережено у файл: {output_filename}")

    except FileNotFoundError:
        print(f"Помилка: Файл {input_filename} не знайдено. Будь ласка, створіть його.")

if __name__ == "__main__":
    print("=== Демонстрація перехоплення власних виключень ===")
    test_sentence = Sentence("Програмування це весело")
    try:
            print("Спроба передати число замість рядка в __setitem__:")
            test_sentence[1] = 125
    except SentenceError as error:
            print(f"Перехоплено виключення: {error}")
    try:
            print("\nСпроба відняти дробове число списку від об'єкта Sentence:")
            result = test_sentence - 3.14
    except SentenceError as error:
            print(f"Перехоплено виключення: {error}")
    input_file = "input_text.txt"
    output_file = "output_text.txt"

    word_for_replace = "погана"
    new_word = "гарна"
    word_for_delete = "мову"
    print(f"Завдання: Замінити '{word_for_replace}' на '{new_word}', видалити слово '{word_for_delete}'\n")
    process_text_file(input_file, output_file, word_for_replace, new_word, word_for_delete)
