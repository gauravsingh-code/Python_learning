# class MyClass : 
#     """ THis is a class which i am using to learn thorugh building"""
#     x = 20

#     def greet(msg) : 
#         print(f"Very Good mornig")

# class Person :
#     def __init__(self, name, email):
#         self.name = name
#         self.email = email


# p1 = Person("Raghav", "abc@gmail.com")

# # print(p1.name, "  ", p1.email)


# # p4 = Person()
# # print(p4)
# # print(MyClass)
# # print(Person)

# class Person:
#   city = "Ahmdabad"  #class property
#   def __init__(self, name):
#     self.name = name

#   def greet(self):
#     return "Hello, " + self.name

#   def welcome(self):
#     message = self.greet()
#     print(message + "! Welcome to our website.")

#   def __str__(self):
#      return f"Name: {self.name} and city: {self.city}"

# p1 = Person("Tobias")
# p1.welcome()
# print(p1.city)
# p1.state = "Guharat"
# p1.city = "Gandhinagar"
# # print(p1.state)
# print(p1)

# p2 = Person("Rahul")
# p2.state = "Rajasthan"
# print(p2)


class Person:
  def __init__(self, fname, lname, age):
    self.firstname = fname
    self.lastname = lname
    self.__age = age # private property

  def printname(self):
    print(self.firstname, self.lastname)

  def get_age(self) :
     return self.__age


class Doctor(Person):
    def __init__(self, fname, lname, age):
       super().__init__(fname, lname, age)
       self.degree = "MBBS"

    def printname(self):
       super().printname()
       print("Degree: ", self.degree)

  
x = Person("Rahul", "Shyam", 45)
x.printname()
print(x.get_age())

y = Doctor("Ram", "Singh", 90)
y.printname()
print(y.get_age())