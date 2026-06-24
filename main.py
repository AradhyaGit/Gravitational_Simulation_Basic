import math     
import pygame

pygame.init()   

#Initializing the window and it's dimensions(800x600 usually works)
WIDTH, HEIGHT = 800, 600    
win = pygame.display.set_mode((WIDTH, HEIGHT))          
pygame.display.set_caption("Gravitational Slingshot Simulation")    

# Constants for the simulation
PLANET_MASS = 100
SHIP_MASS = 7   
G = 7
FPS = 60    
PLANET_SIZE = 65
OBJ_SIZE = 7   
VELOCITY_SCALE = 80

# Load the background image, planet with correct size  
BG = pygame.transform.scale(pygame.image.load("background.jpg"), (WIDTH, HEIGHT)) 
PLANET = pygame.transform.scale(pygame.image.load("uranus.png"), (PLANET_SIZE * 2, PLANET_SIZE * 2))

#Initialising the colours needed (in order of RGB values)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)  


class Planet:
    def __init__(self, x, y, mass):
        self.x = x
        self.y = y
        self.mass = mass    

    def draw(self): 
        win.blit(PLANET, (self.x - PLANET_SIZE, self.y - PLANET_SIZE))  #Draws the planet image at the position of the planet    



class Spaceship: 
    def __init__(self, x, y, vel_x, vel_y, mass):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.mass = mass


    def move(self, planet=None):  #MOVE METHOD    
        distance = math.sqrt((self.x - planet.x) ** 2 + (self.y - planet.y) ** 2)  
        force = (G * self.mass * planet.mass) / distance **2
            
        acceleration = force / self.mass
        angle = math.atan2((planet.y - self.y), (planet.x - self.x))        

        acceleration_x = acceleration * math.cos(angle) 
        acceleration_y = acceleration * math.sin(angle) 

        self.vel_x += acceleration_x    #Accln changes velocity
        self.vel_y += acceleration_y

        self.x += self.vel_x    #Velocity changes position
        self.y += self.vel_y


    def draw(self):  #DRAW METHOD
        pygame.draw.circle(win, RED, (int(self.x), int(self.y)), OBJ_SIZE)  #Draws a red circle at the position of the spaceship


def create_ship(location, mouse):
    temp_x, temp_y = location   
    mouse_x, mouse_y = mouse
    vel_x = (mouse_x - temp_x)/VELOCITY_SCALE  #Velocity scale divides the velcocity by 100 so we see spacehship move
    vel_y = (mouse_y - temp_y)/VELOCITY_SCALE   
    obj = Spaceship(temp_x, temp_y, vel_x, vel_y, SHIP_MASS)  #Creates a new spaceship object with the calculated velocity components
    return obj


#MAIN PYGAME LOOP   
def main():
    running = True
    clock = pygame.time.Clock()  #Initialising the clock to control the frame rate      

    planet = Planet(WIDTH//2, HEIGHT//2, PLANET_MASS)  #Creates a planet object at the center of the window with the specified mass
    objects = []  #List to hold all the objects in the simulation
    temp_obj_pos = None  #Temporary variable to hold the position of the object with first mouse click


    while running:  
        clock.tick(FPS)

        mouse_pos = pygame.mouse.get_pos()  #Get the current position of the mouse in x,y coords


        for event in pygame.event.get(): #If a certian event occurs, the program terminates, such as closing the window
            if event.type == pygame.QUIT:
                running = False 


            if event.type == pygame.MOUSEBUTTONDOWN:    
                if temp_obj_pos:
                    obj = create_ship(temp_obj_pos, mouse_pos)  
                    objects.append(obj)  #Add the new spaceship object to the list of objects
                    temp_obj_pos = None

                else:
                    temp_obj_pos = mouse_pos  #Store the position of the first mouse click to the object


 
        win.blit(BG, (0, 0))     #Draws the background image onto the window
            
        if temp_obj_pos:      
            pygame.draw.line(win, WHITE, temp_obj_pos, mouse_pos, 3) #Draws a white line from the position of the first mouse click to the current position of the mouse            
            pygame.draw.circle(win, RED, temp_obj_pos, OBJ_SIZE)  #Draws a red circle at the position of the first mouse click            
                

        for obj in objects[:]:  #Iterates through the list of objects and calls the draw and move methods for each object 
            obj.draw()  #Calling the draw method of the spaceship which was predefined using self.draw()
            obj.move(planet)  #Calling the move method of the spaceship which was predefined using self.move()
                
            off_screen = obj.x < 0 or obj.y < 0 or obj.x > WIDTH or obj.y > HEIGHT  #Checks if the spaceship is off the screen so CPU isn't overloaded  
            collision = math.sqrt((obj.x - planet.x) ** 2 + (obj.y - planet.y) ** 2) < PLANET_SIZE    
            if off_screen or collision:
                objects.remove(obj)  

        planet.draw() 


        pygame.display.update()  #Updates the display to show the background image


    pygame.quit()  #Closes the program and while loop

       
if __name__ == "__main__":
    main()
