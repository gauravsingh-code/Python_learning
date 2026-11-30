try:
   file = open("demofile.txt", "rt")
   print(file.read())
   file.close()
except FileNotFoundError:
   print("THe file was not found.")


# writing to that file
# with open("demofile.txt", "r") as f : 
    # f.write("\nHow are you ")
    # f.write("\nI am fine")
    # print(f.read())

# with open("demofile.txt", "w") as f:
#   f.write("Woops! I have deleted the content!")

# with open("demofile.txt") as f:
#     # print(f.readline())  read only one line
#     for x in f:
#         print(x)

#deleting this file
import os
# os.remove("demofile.txt")

if os.path.exists("demofile.txt"):
   os.remove("demofile.txt")
   print("file deleted ...")
else:
   print("The file does not exist")