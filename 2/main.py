import random
import math

def sigmoid(x):
    return 1 / (1 + math.exp(-x))

def sigmoid_derivative(x):
    return x * (1 - x)


inputs  = [[0, 0], [0, 1], [1, 0], [1, 1]]
outputs = [0, 1, 1, 0]


random.seed(42)
rand = lambda: random.uniform(0, 1)

w_h1 = [rand(), rand()]
w_h2 = [rand(), rand()]
w_o  = [rand(), rand()]
b_h1 = rand()
b_h2 = rand()
b_o  = rand()

print("-" * 60)
print("Weight and bias before the learning phase:")
print(f"neuron_hidden1.weights  {w_h1}")
print(f"neuron_hidden2.weights  {w_h2}")
print(f"neuron_output.weights   {w_o}")
print(f"neuron_hidden1.bias     {b_h1}")
print(f"neuron_hidden2.bias     {b_h2}")
print(f"neuron_output.bias      {b_o}")
print("-" * 60)
print("Learning in progress..")

#Treningova faze---------------------------------------------------------------------------------------------------
lr = 0.1
epochs = 100000

for _ in range(epochs):
    for i in range(4):
        x1, x2 = inputs[i]
        target  = outputs[i]

        #forward pass
        h1 = sigmoid(w_h1[0]*x1 + w_h1[1]*x2 + b_h1)
        h2 = sigmoid(w_h2[0]*x1 + w_h2[1]*x2 + b_h2)
        o  = sigmoid(w_o[0]*h1  + w_o[1]*h2   + b_o)

        #backward pass
        err_o  = (target - o) * sigmoid_derivative(o)
        err_h1 = err_o * w_o[0] * sigmoid_derivative(h1)
        err_h2 = err_o * w_o[1] * sigmoid_derivative(h2)

        #aktualizace vah
        w_o[0]  += lr * err_o  * h1
        w_o[1]  += lr * err_o  * h2
        b_o     += lr * err_o

        w_h1[0] += lr * err_h1 * x1
        w_h1[1] += lr * err_h1 * x2
        b_h1    += lr * err_h1

        w_h2[0] += lr * err_h2 * x1
        w_h2[1] += lr * err_h2 * x2
        b_h2    += lr * err_h2

print("-" * 60)
print("Weight and bias after the learning phase:")
print(f"neuron_hidden1.weights  {w_h1}")
print(f"neuron_hidden2.weights  {w_h2}")
print(f"neuron_output.weights   {w_o}")
print(f"neuron_hidden1.bias     {b_h1}")
print(f"neuron_hidden2.bias     {b_h2}")
print(f"neuron_output.bias      {b_o}")
print("-" * 60)
print("Testing in progress..")
print("-" * 60)

#Testovaci faze---------------------------------------------------------------------------------------------------
print(f"{'Guess':<25} {'Expected output':<20} {'Is it equal?'}")
correct = 0
for i in range(4):
    x1, x2 = inputs[i]
    target  = outputs[i]

    h1 = sigmoid(w_h1[0]*x1 + w_h1[1]*x2 + b_h1)
    h2 = sigmoid(w_h2[0]*x1 + w_h2[1]*x2 + b_h2)
    o  = sigmoid(w_o[0]*h1  + w_o[1]*h2   + b_o)

    guess = round(o)
    equal = guess == target
    if equal:
        correct += 1
    print(f"{o:<25} {target:<20} {equal}")

print(f"success is {correct / 4 * 100} %")
print("-" * 60)