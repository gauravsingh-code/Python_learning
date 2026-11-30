text = " Pune, 1200 , 25000"
parts = [value.strip() for value in text.split(",")]

print(parts)


#saving this content to the .txt file 
from pathlib import Path

output_path = Path(__file__).resolve().parent.parent/"parts.txt"
output_path.write_text("\n".join(parts), encoding="utf-8")

print(f"Saved to path: {output_path} ")
#destructing
city , area, price = parts
print(city)
print(area, "  ", price)
print(parts)
print(type(parts))

print(f"House in {city}, area = {area}, price = {price}")
parts2 = "|".join(parts)
print(parts2)
print(type(parts2))

print(__file__)
# print(__dir__)

import json
x = {
  "name": "John",
  "age": 30,
  "city": "New York"
}

print(x)
print(type(x))

y = json.dumps(x)
print(y)
print("type : ", type(y))

