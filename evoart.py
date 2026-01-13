import random
import math
from PIL import Image, ImageDraw


def make_polygon():
    cx = random.randint(20, 180)
    cy = random.randint(20, 180)

    size = random.randint(5, 40)

    num_points = random.randint(3, 5)

    coords = []
    for i in range(num_points):
        angle = 2 * math.pi * i / num_points + random.uniform(-0.5, 0.5)
        point_radius = size * random.uniform(0.7, 1.3)
        x = max(0, min(200, int(cx + point_radius * math.cos(angle))))
        y = max(0, min(200, int(cy + point_radius * math.sin(angle))))
        coords.append((x, y))

    color = (
        random.randint(0, 255),
        random.randint(0, 255),
        random.randint(0, 255),
        random.randint(20, 120)
    )

    return (coords, color)

def initialise():
    """Initialize with exactly 100 polygons."""
    return [make_polygon() for _ in range(100)]


def draw(solution):
    image = Image.new("RGB", (200, 200), (255, 255, 255))
    canvas = ImageDraw.Draw(image, "RGBA")
    for polygon in solution:
        canvas.polygon(polygon[0], fill=polygon[1])
    return image


def select(population, tournament_size=7):
    return [
        max(random.sample(population, tournament_size), key=lambda i: i.fitness)
        for _ in range(2)
    ]

def combine(parent1, parent2):
    if random.random() < 0.7:
        a = min(len(parent1), len(parent2))
        if a < 3:
            return parent1
        cut1 = random.randint(0, a // 3)
        cut2 = random.randint(2 * a // 3, a - 1)

        child = parent1[:cut1] + parent2[cut1:cut2] + parent1[cut2:]
    else:
        max_len = max(len(parent1), len(parent2))
        child = []
        for i in range(max_len):
            if i < len(parent1) and i < len(parent2):
                child.append(parent1[i] if random.random() < 0.5 else parent2[i])
            elif i < len(parent1):
                child.append(parent1[i])
            else:
                child.append(parent2[i])

    return child

def mutate(solution, rate):
    """Multiple mutation strategies."""
    solution = list(solution)
    mutation_type = random.random()

    if mutation_type < 0.4:
        i = random.randrange(len(solution))
        polygon = list(solution[i])

        if random.random() < 0.7:
            coords = list(polygon[0])
            point_idx = random.randrange(len(coords))
            x, y = coords[point_idx]

            new_x = max(0, min(int(x + random.normalvariate(0, 10)), 200))
            new_y = max(0, min(int(y + random.normalvariate(0, 10)), 200))
            coords[point_idx] = (new_x, new_y)
            polygon[0] = coords
        else:
            color = list(polygon[1])
            channel = random.randrange(4)
            std = 20 if channel < 3 else 10
            color[channel] = max(0, min(int(color[channel] + random.normalvariate(0, std)), 255))
            polygon[1] = tuple(color)

        solution[i] = tuple(polygon)

    elif mutation_type < 0.6 and len(solution) < 100:
        solution.append(make_polygon())

    elif mutation_type < 0.8 and len(solution) > 10:
        i = random.randrange(len(solution))
        solution.pop(i)

    elif mutation_type < 0.9:
        if len(solution) > 10:
            start = random.randrange(len(solution) - 5)
            end = start + random.randint(3, min(10, len(solution) - start))
            segment = solution[start:end]
            random.shuffle(segment)
            solution[start:end] = segment

    else:
        if len(solution) > 1:
            i, j = random.sample(range(len(solution)), 2)
            solution[i], solution[j] = solution[j], solution[i]

    return solution

def evolve(population, args):
    pop_size = int(args["--pop-size"])
    current_gen = population.evals // pop_size
    total_gens = int(args["--generations"])

    survival_rate = max(0.3, 0.6 - (0.3 * current_gen / total_gens))
    best = population.current_best
    population.survive(fraction=survival_rate)

    try:
        population.breed(parent_picker=select, combiner=combine)
    except Exception as e:
        print(f"Warning: Breed operation failed: {e}")
        needed = pop_size - len(population.individuals)
        if needed > 0:
            new_individuals = [population.create_individual(initialise()) for _ in range(needed)]
            population.individuals.extend(new_individuals)

    population.mutate(mutate_function=mutate, rate=0.2)

    population.individuals = [ind for ind in population.individuals if ind is not None]

    if len(population.individuals) < pop_size:
        needed = pop_size - len(population.individuals)
        new_individuals = [population.create_individual(initialise()) for _ in range(needed)]
        population.individuals.extend(new_individuals)

    if best not in population.individuals and best is not None:
        population.individuals[-1] = best

    return population