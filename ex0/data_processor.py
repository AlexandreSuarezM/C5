# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    data_processor.py                                  :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: asuarez <asuarez@student.42.fr>            +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/12/11 13:56:44 by asuarez           #+#    #+#              #
#    Updated: 2026/12/11 17:11:50 by asuarez          ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

'''
Abstract clases

Its a addon of a def that goes in a class 
that forces every subclass to ahve that 
def in it 
It can be overrided but ut has to exist

import abc

@abstract
def __init__(self):
    super().__init__(self)

Python has:
    Type notes Desciption of the types a method expects or returns 
    tipically not enforced at runtim

    Runtime validation
        Checks occurt at execution

***********************************************************
understanding the architectures:

Data procesor 
Abstract base class 
has 
validate    ingeest   output

those features are inherited onto
Procesors of
text numberic 
logs 
Data procesor has features
And each specialized data procesor its a subcclass
validation accepts any tipe
and returns a bool based on if the current data procesor
accepts the data or no 
This is a way to not break the code if data is misplaced 
This is the polymorphism thing 
A method that accepts multiple types
The idea of it it o have 
processors = [
    NumericProcessor(),
    TextProcessor(),
    LogProcessor()
]
and be able to 
for processor in processors:
    processor.validate(some_data)

So it works ahs a generalization 

isinstance(data, datatype)-> bool 

The architecture
is gets data 
it pases validation via isinstance (data , datatipe)
validation gets the amount of data and the data
for that first  we check si there data
with the data we valdiate the data
so we do isinstance data 
isinstance data fore each int string and dic data tipe 
the return True if data was good false if not 
befoe ingestion was data validated ? 
either check for valdiate make validate in ingest 

1. Type checking
Built-in	Purpose	Example
isinstance()	Check an object's type	isinstance(x, int)
type()	Get exact type	type(x)
issubclass()	Check class inheritance	issubclass(bool, int)
callable()	Check if something can be called	callable(func)

2. Type conversion
Built-in	Converts to	Example
int()	Integer	int("42")
float()	Float	float("3.14")
str()	String	str(42)
bool()	Boolean	bool(1)
list()	List	list("abc")
tuple()	Tuple	tuple([1, 2])
dict()	Dictionary	dict(a=1)
set()	Set	set([1, 2, 2])

3. Iteration and conditions
Built-in	Purpose	Example
all()	True if ALL elements satisfy condition	all(x > 0 for x in data)
any()	True if AT LEAST ONE satisfies condition	any(x > 0 for x in data)
enumerate()	Index + value	enumerate(data)
zip()	Combine iterables	zip(a, b)
range()	Generate number sequence	range(5)
map()	Apply function to elements	map(str, data)
filter()	Filter elements	filter(bool, data)
iter()	Get iterator	iter(data)
next()	Get next iterator item	next(iterator)
reversed()	Reverse iteration	reversed(data)
sorted()	Return sorted list	sorted(data)

4. Lists, numbers and calculations
Built-in	Purpose	Example
len()	Number of elements	len(data)
sum()	Sum elements	sum([1, 2, 3])
min()	Minimum	min(data)
max()	Maximum	max(data)
abs()	Absolute value	abs(-5)
round()	Round number	round(3.14159, 2)
pow()	Power	pow(2, 3)
divmod()	Quotient and remainder	divmod(10, 3)

5. Strings and objects
Built-in	Purpose	Example
print()	Display output	print(data)
input()	Read user input	input()
repr()	Representation of object	repr("hello")
format()	Format values	format(3.14, ".2f")
dir()	List object attributes	dir(data)
getattr()	Get attribute	getattr(obj, "name")
hasattr()	Check attribute exists	hasattr(obj, "name")
setattr()	Set attribute	setattr(obj, "name", "John")

6. Object-oriented programming
Built-in	Purpose
super()	Access next implementation in inheritance chain
property()	Create managed attributes
staticmethod()	Define static method
classmethod()	Define class method
object	Base class of Python classes

7. Exception handling
Keyword / built-in	Purpose
try	Execute potentially problematic code
except	Catch exceptions
raise	Raise an exception
finally	Execute cleanup code
Exception	Base class for most exceptions
ValueError	Invalid value
TypeError	Incorrect type or operation
IndexError	Invalid sequence index
KeyError	Missing dictionary key
AttributeError	Missing attribute
'''


from abc import ABC, abstractmethod
from typing import Any


class DataProcessor(ABC):
    def __init__(self):
        self.data = []
        self.rank = 0

    @abstractmethod
    def validate(self, data: Any) -> bool:
        pass

    @abstractmethod
    def ingest(self, data: Any) -> None:
        pass

    def output(self) -> tuple[int, str]:
        if not self.data:
            raise IndexError("No data available")
        result = (self.rank, self.data.pop(0))
        self.rank += 1
        return result

    def _check_and_store(self, data: Any, accepted_types: tuple) -> None:
        if isinstance(data, list):
            if not all(isinstance(item, accepted_types) for item in data):
                raise ValueError("Invalid data")
            self.data.extend(str(item) for item in data)

        elif isinstance(data, accepted_types):
            self.data.append(str(data))

        else:
            raise ValueError("Invalid data")


class NumericProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        if isinstance(data, list):
            return all(isinstance(item, (int, float)) and not isinstance(item, bool) for item in data)
        return isinstance(data, (int, float)) and not isinstance(data, bool)

    def ingest(self, data: int | float | list[int | float]) -> None:
        if not self.validate(data):
            raise ValueError("Improper numeric data")
        self._check_and_store(data, (int, float))


class TextProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        if isinstance(data, list):
            return all(isinstance(item, str) for item in data)
        return isinstance(data, str)

    def ingest(self, data: str | list[str]) -> None:
        if not self.validate(data):
            raise ValueError("Improper text data")
        self._check_and_store(data, (str,))


class LogProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        def valid_log(item: Any) -> bool:
            return (
                isinstance(item, dict)
                and all(
                    isinstance(k, str) and isinstance(v, str)
                    for k, v in item.items()
                )
            )

        if isinstance(data, list):
            return all(valid_log(item) for item in data)
        return valid_log(data)

    def ingest(self, data: dict[str, str] | list[dict[str, str]]) -> None:
        if not self.validate(data):
            raise ValueError("Improper log data")

        if isinstance(data, dict):
            self.data.append(
                f"{data.get('log_level', '')}: {data.get('log_message', '')}"
            )
        else:
            for item in data:
                self.data.append(
                    f"{item.get('log_level', '')}: {item.get('log_message', '')}"
                )


if __name__ == "__main__":
    print("=== Code Nexus - Data Processor ===")

    numeric = NumericProcessor()
    text = TextProcessor()
    logs = LogProcessor()

    print("Testing Numeric Processor...")
    print("Trying to validate input '42':", numeric.validate(42))
    print("Trying to validate input 'Hello':", numeric.validate("Hello"))

    print("Test invalid ingestion of string 'foo' without prior validation:")
    try:
        numeric.ingest("foo")  # type: ignore[arg-type]
    except ValueError as e:
        print("Got exception:", e)

    numeric.ingest([1, 2, 3, 4, 5])
    print("Extracting 3 values...")
    for _ in range(3):
        rank, value = numeric.output()
        print(f"Numeric value {rank}: {value}")

    print("\nTesting Text Processor...")
    print("Trying to validate input '42':", text.validate(42))
    text.ingest(["Hello", "Nexus", "World"])
    print("Extracting 1 value...")
    rank, value = text.output()
    print(f"Text value {rank}: {value}")

    print("\nTesting Log Processor...")
    print("Trying to validate input 'Hello':", logs.validate("Hello"))

    logs.ingest([
        {"log_level": "NOTICE", "log_message": "Connection to server"},
        {"log_level": "ERROR", "log_message": "Unauthorized access!!"}
    ])

    print("Extracting 2 values...")
    for _ in range(2):
        rank, value = logs.output()
        print(f"Log entry {rank}: {value}")
