prices = [250000, 300000, 150000]

for number, price in enumerate(prices, start =1):
    print(f"House {number} : {price}")


# if want to traverse 2 lists parallery
cities = ["Pune", "Mumbai", "Nagpur"]
prices = [250000, 900000, 150000]

print("-------------------------")
for city, price in zip(cities, prices):
    print(f"{city}: {price}")


# Generators
def get_prices():
    yield 100
    yield 110
    yield 120
    yield 130

prices = get_prices()
print(prices)

print(next(prices))  # 100
print(next(prices))  # 110
print(next(prices))  # 120
print(next(prices))  # 130
# print(next(prices))  gives error 