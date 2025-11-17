from PIL import Image
import numpy as np
import heapq
import cv2

class Node:
    def __init__(self, position, parent=None):
        self.position = position
        self.parent = parent
        self.g = 0  # Cost from start to current node
        self.h = 0  # Heuristic cost to goal
        self.f = 0  # Total cost

    def __lt__(self, other):
        return self.f < other.f

class Pathfinder:
    def __init__(self):
        self.cost_map = []
        self.directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        
        self.min_thres = 150
        self.inflation_radius = 7

    def inflateGrid(self, grid):
        obstacle_mask = np.uint8(grid != 0) 
        dist = cv2.distanceTransform(obstacle_mask, cv2.DIST_L2, 3)
        
        inflated = np.full(obstacle_mask.shape, 255)
        inside_inflation = dist < self.inflation_radius
        inflated[inside_inflation] = ((dist[inside_inflation] / self.inflation_radius) * 255 ).astype(np.uint8) 
        inflated[grid == 255] = 255 
        return inflated

    def convertToCostMap(self, filepath):
        img = Image.open(filepath)
        grid = np.array(img)
        self.cost_map = self.inflateGrid(grid)

    def heuristic(self, a, b):
        # Using Manhattan distance for grid
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def a_star(self, start, end):
        heap = []
        checked = set()

        start_node = Node(start)
        end_node = Node(end)
        heapq.heappush(heap, start_node)

        while heap:
            current_node = heapq.heappop(heap)
            checked.add(current_node.position)

            if current_node.position == end_node.position:
                path = []
                while current_node:
                    path.append(current_node.position)
                    current_node = current_node.parent
                return path[::-1] 
        
            for dx, dy in self.directions:
                neighbor_pos = (current_node.position[0] + dx, current_node.position[1] + dy)
                
                # Check boundaries
                if (0 <= neighbor_pos[0] < len(self.cost_map)) and (0 <= neighbor_pos[1] < len(self.cost_map[0])):
                    neighbor_value = self.cost_map[neighbor_pos[0]][neighbor_pos[1]]
                    if neighbor_value < self.min_thres: 
                        continue
                    
                    if neighbor_pos in checked:
                        continue
                    
                    neighbor_node = Node(neighbor_pos, current_node)
                    neighbor_node.g = current_node.g + neighbor_value
                    neighbor_node.h = self.heuristic(neighbor_pos, end_node.position)
                    neighbor_node.f = neighbor_node.g + neighbor_node.h
                    
                    # Check if node is already in open_list with lower f
                    if any(open_node.position == neighbor_node.position and open_node.f <= neighbor_node.f for open_node in heap):
                        continue
                    
                    heapq.heappush(heap, neighbor_node)
    
        return None 


import matplotlib.pyplot as plt

start = (40, 40)
goal = (20, 63)

pth = Pathfinder()
pth.convertToCostMap("room_map.pgm")
path = np.array(pth.a_star(start, goal))

plt.imshow(pth.cost_map, cmap='gray', interpolation='nearest')
plt.title("Cost Map (Grayscale)")
plt.colorbar(label="Cost")

try:
    plt.plot(path[:,1], path[:,0], color='blue', linewidth=2, label='Path')
except:
    pass

plt.scatter(start[1], start[0], color='green', s=50, label='Start')  # (x=col, y=row)
plt.scatter(goal[1], goal[0], color='red', s=50, label='Goal')
plt.show()