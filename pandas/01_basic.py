import pandas as pd 
from pathlib import Path
# df = pd.read_csv('data.csv')

csv_path = Path(__file__).parent.parent/"archive"/"sources.csv"
# print(__file__)
# print(Path(__file__).resolve())
# print(Path(__file__).resolve().parent)
# print(csv_path)

# df = pd.read_csv(csv_path)
# print(df)

# print(df.to_string())
# print(df)
# myvar = pd.DataFrame(csv_path)

json_path = Path(__file__).resolve().parent.parent/"archive"/"data.json"
df = pd.read_csv(csv_path)
# print(df.to_string())
print(df.head())
print(df.info())

# to remove the null values & if want to change in original then inplace 
df.dropna(inplace=True)
print(df.to_string())
























# mydataset = {
#     'cars' : ["BMW", "Volvo", "Ford"],
#     'passings' : [3,5,8]
# }

# myvar = pd.DataFrame(mydataset)
# print(myvar)
# print(myvar[0][1])
# print(myvar[1][2])
# print(pd.__version__)

# a = [1,7,2]
# myvar = pd.Series(a)
# print(type(myvar))
# print(myvar[2])

# myvar = pd.Series(a, index = ["x","y",'z'])
# print(myvar)

# calories = {"day1": 420, "day2": 380, "day3": 390}
# myvar = pd.Series(calories)
# print(myvar)
# print(myvar['day2'])

# calories = {"day1": 420, "day2": 380, "day3": 390}
# myvar = pd.Series(calories, index=['day1','day2'])
# print(myvar)
