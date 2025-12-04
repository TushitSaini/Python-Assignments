meals = []
calories = []
n = int(input("Enter number of meals: "))
for i in range(n):
    meal = input("Meal name: ")
    cal = int(input("Calories: "))
    meals.append(meal)
    calories.append(cal)
    total = sum(calories)
    average = total / len(calories)
    limit = int(input("Enter daily limit: "))