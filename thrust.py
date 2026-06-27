import math     
import pygame
import random

pygame.init() 
pygame.font.init()   

#Initializing the window and it's dimensions(800x600 usually works)
WIDTH, HEIGHT = 1370, 700    
win = pygame.display.set_mode((WIDTH, HEIGHT))          
pygame.display.set_caption("Gravitational Slingshot Simulation")  
FONT = pygame.font.SysFont("bahnschrift", 24)  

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
PLANET = pygame.transform.scale(pygame.image.load("uranus.png"), (PLANET_SIZE * 2.4, PLANET_SIZE * 2.4))
SPACESHIP = pygame.transform.scale(pygame.image.load("indian_rocket.png"), (OBJ_SIZE * 9.2, OBJ_SIZE * 9.2))

#Initialising the colours needed (in order of RGB values)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)  
GREEN = (0, 255, 0)

class Planet:
    def __init__(self, x, y, mass):
        self.x = x
        self.y = y
        self.mass = mass  
        self.rotation_angle = 0
        

    def draw(self): 
        #win.blit(PLANET, (self.x - PLANET_SIZE, self.y - PLANET_SIZE))  #Draws the planet image at the position of the planet    
        self.rotation_angle += 0.3  #Adding rotation to the planet
        rotated_planet = pygame.transform.rotate(PLANET, self.rotation_angle)
        new_rect = rotated_planet.get_rect(center=(self.x, self.y))
        win.blit(rotated_planet, new_rect.topleft)


class Spaceship: 
    def __init__(self, x, y, vel_x, vel_y, mass):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.mass = mass

        self.trail = []  # Initialize the trail list to store previous positions of the spaceship                                                                                   
        self.trail_max_length = 20000

        self.is_thrusting = False

    def move(self, planet=None):  #MOVE METHOD 

        keys = pygame.key.get_pressed()
        thrust_power = 0.01
        self.is_thrusting = False

        if keys[pygame.K_s]:
            self.vel_y += thrust_power
            self.is_thrusting = True

        if keys[pygame.K_w]:
            self.vel_y -= thrust_power
            self.is_thrusting = True

        if keys[pygame.K_d]:
            self.vel_x += thrust_power
            self.is_thrusting = True

        if keys[pygame.K_a]:
            self.vel_x -= thrust_power
            self.is_thrusting = True


        distance = math.sqrt((self.x - planet.x) ** 2 + (self.y - planet.y) ** 2)  
        force = (G * self.mass * planet.mass) / distance **2
            
        acceleration = force / self.mass
        angle = math.atan2((planet.y - self.y), (planet.x - self.x))        

        acceleration_x = acceleration * math.cos(angle) 
        acceleration_y = acceleration * math.sin(angle) 

        self.vel_x += acceleration_x    #Accln changes velocity
        self.vel_y += acceleration_y

        #Simulating drag or friction to slow down the spaceship over time like in reality
        self.vel_x *= 0.9999 
        self.vel_y *= 0.9999

        self.x += self.vel_x    #Velocity changes position
        self.y += self.vel_y
    
        self.trail.append((self.x, self.y))  # Append the current position to the trail list 
        if len(self.trail) > self.trail_max_length: 
            self.trail.pop(0)  # Remove the oldest position if the trail exceeds the maximum length
        #This is how I make the fading effect of the trail.




    def draw(self):  #DRAW METHOD

        #Creating a transparent overlay surface for the trail
        trail_overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

        for i, pos in enumerate(self.trail):    
            fraction = i / len(self.trail)  #Trick to cause the disappearing effect of the trail

            alpha = int(fraction * 255)
            disappearing_radius = 2

            pygame.draw.circle(trail_overlay, (255, 245, 0, alpha), (int(pos[0]), int(pos[1])), disappearing_radius)

        win.blit(trail_overlay, (0, 0))   #Layering the transparent overlay over the screen

        #pygame.draw.circle(win, RED, (int(self.x), int(self.y)), OBJ_SIZE)  #Draws a red circle at the position of the spaceship
        angle_rad = math.atan2(self.vel_x, self.vel_y)
        angle_deg = math.degrees(angle_rad)
        final_angle = angle_deg - 180


        if self.is_thrusting:  #Adding flame
            flame_angle = angle_rad + math.pi
            flame_x = self.x + 36 * math.sin(flame_angle)
            flame_y = self.y + 36 * math.cos(flame_angle)

            flame_x += 2 * math.cos(flame_angle)
            flame_y -= 2 * math.sin(flame_angle)

            pygame.draw.circle(win, (0, 191, 255), (int(flame_x), int(flame_y)), random.randint(5, 9))
            pygame.draw.circle(win, (255, 255, 255), (int(flame_x), int(flame_y)), random.randint(2,4))


        rotated_ship = pygame.transform.rotate(SPACESHIP, final_angle)
        new_rect_ship = rotated_ship.get_rect(center=(int(self.x), int(self.y)))
        win.blit(rotated_ship, new_rect_ship.topleft)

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

    stars = []  #Setting up twinkling stars
    for _ in range(400):
        star_x = random.randint(0, WIDTH)
        star_y = random.randint(0, HEIGHT)

        twinkle_speed = random.uniform(0.05, 0.15)
        phase = random.uniform(0, math.pi * 2)
        stars.append({"x": star_x, "y": star_y, "speed": twinkle_speed, "phase": phase})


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
        for star in stars:       #BLINKING STARS
            star["phase"] += star["speed"]
            brightness = int(127 + 128 * math.sin(star["phase"]))
            brightness = max(0, min(255, brightness))

            pygame.draw.circle(win, (brightness, brightness, int(brightness * 0.85)), (star["x"], star["y"]), 2)

            
        if temp_obj_pos:      
            pygame.draw.line(win, WHITE, temp_obj_pos, mouse_pos, 3) #Draws a white line from the position of the first mouse click to the current position of the mouse            
            pygame.draw.circle(win, RED, temp_obj_pos, OBJ_SIZE)  #Draws a red circle at the position of the first mouse click            
                

        for obj in objects[:]:  #Iterates through the list of objects and calls the draw and move methods for each object 
            obj.draw()  #Calling the draw method of the spaceship which was predefined using self.draw()
            obj.move(planet)  #Calling the move method of the spaceship which was predefined using self.move()
                
            off_screen = obj.x < 0 or obj.y < 0 or obj.x > WIDTH or obj.y > HEIGHT  #Checks if the spaceship is off the screen so CPU isn't overloaded  
            dist_from_planet = math.sqrt((obj.x - planet.x) ** 2 + (obj.y - planet.y) ** 2)
            collision = dist_from_planet < PLANET_SIZE    
            if off_screen or collision:
                objects.remove(obj)  

            speed = math.sqrt((obj.vel_x ** 2) + (obj.vel_y **2))    
            display_speed = int(speed * 1000)
            speed_text = FONT.render(f"LVM3 Velocity: {display_speed} km/s", True, WHITE) 
            win.blit(speed_text, (10, 15)) 
            
            altitude = max(0, dist_from_planet - PLANET_SIZE)
            display_dist = int(altitude * 1000)
            distance_text = FONT.render(f"Collision Distance: {display_dist} km", True, WHITE)
            win.blit(distance_text, (10, 45))


        planet.draw() 


        pygame.display.update()  #Updates the display to show the background image


    pygame.quit()  #Closes the program and while loop

       
if __name__ == "__main__":
    main()
