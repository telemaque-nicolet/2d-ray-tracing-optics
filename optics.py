# -*- coding: utf-8 -*-
"""
Created on Sat Nov 28 12:54:22 2026

@author: telem
"""

import numpy as np

#----------------------------------------------------------------------------------------------------------------------------

class Ray: # defines what a ray is 
    
    def __init__(self, origin, direction, wavelength=0.55, color="crimson"):
        
        self.origin = np.array(origin, dtype=float) # the ray will have its own array containing its origin
        
        d = np.array(direction, dtype=float) # creates the ray's direction vector
        
        self.direction = d / np.linalg.norm(d) # transforms the direction vector into a unit vector
        
        self.wavelength = float(wavelength)
        
        self.color = color
        
        self.path = [self.origin.copy()] # stores the ray's initial position
        
        
    def advance_to(self, point, new_direction=None): # new_direction is none if no diopter is encountered
            
        point = np.array(point, dtype=float) # converts point into a position vector
            
        self.origin = point # moves the ray to the point
            
        self.path.append(point.copy()) # saves current ray's position
        
        if new_direction is not None: # i.e. if the ray is deflected
            
            d = np.array(new_direction, dtype=float) # defines d as the new direction vector
                
            self.direction = d / np.linalg.norm(d) # normalizes d
             
                
    def propagate_free(self, distance): # defines the ray's movement w/o deflection
            
        next_point = self.origin + distance * self.direction # In air, the ray travels a distance in the direction of the vector "self.direction"
            
        self.advance_to(next_point) # the ray continues its path

#----------------------------------------------------------------------------------------------------------------------------

class SphericalDiopter: # defines a 2D arc ; we use algebraic distances (C = diopter's center ; S = intersection between diopter and optical axis)

    def __init__(self, vertex_x, radius, aperture): 

        self.vertex_x = float(vertex_x) # vertex_x = x coordinate of point S
        
        self.radius = float(radius) # radius = SC (>0 means convex ; <0 means concave)
        
        self.aperture = float(aperture)
        
        self.center = np.array([self.vertex_x + self.radius, 0.0], dtype=float) # SC = xc - xs  =>  xc = xs + SC

    def intersect(self, ray): # returns the intersection point between a ray and the diopter

        L = ray.origin - self.center # CO vector (O is the ray's origin and C the diopter's center)
        
        b = np.dot(ray.direction, L) # scalar product d.CO = -OH -> projection of CO onto the ray's trajectory
        
        c = np.dot(L, L) - self.radius**2 # ||CO||^2 - R^2 -> c>0 means the ray's origin is outside the circle ; c<0 means the ray's origin is inside the circle

        delta = b**2 - c
        
        if delta < 0:
            return None # no real solution -> no intersection

        sqrt_delta = np.sqrt(delta)

        for t in (-b - sqrt_delta, -b + sqrt_delta): # tests the two solutions, beginning with the closest from point O
        
            if t <= 1e-9: # the ray can't go back the source so OP > 0 (P is the intersection point)
            
                continue

            point = ray.origin + t * ray.direction # O + t*d

            if abs(point[1]) > self.aperture / 2: # /yi/ > h/2
            
                continue # rejects the point on the circle but not on the real lens

            if (point[0] - self.center[0]) * self.radius > 0: # condition : (x_I - x_C) * SC <= 0
                
                continue # rejects the point on the wrong side of the diopter

            return point # returns the point where the ray encounters the diopter

        return None # the ray does not encounter the diopter
    
    def refract(self, ray, point, n1, n2): # defines the new direction vector for the refracted rays ; we use the vector form

        n = (point - self.center) / abs(self.radius) # unit normal vector to the diopter at point I (impact point)

        if np.dot(ray.direction, n) > 0: # checks and guarantees that the normal vector points toward the incident medium
            n = -n

    # vector form of the Snell-Descartes' Law
    
        r = n1 / n2
        c = -np.dot(n, ray.direction)
        k = 1.0 - r**2 * (1.0 - c**2)

        if k < 0: # total internal reflection
            return ray.direction + 2.0 * c * n

        return r * ray.direction + (r * c - np.sqrt(k)) * n # refraction

#----------------------------------------------------------------------------------------------------------------------------

class ThickLens: # models a thick lens composed of two spherical diopters

    def __init__(self, vertex_x, thickness, r1, r2, aperture, n, cauchy_b=0.0):
        
        self.vertex_x = float(vertex_x)
        self.thickness = float(thickness)
        self.r1 = float(r1)
        self.r2 = float(r2)
        self.aperture = float(aperture)
        self.n = float(n)
        self.cauchy_b = float(cauchy_b)

        self.d1 = SphericalDiopter(self.vertex_x, self.r1, self.aperture) # first diopter is in S1 (vertex_x)
        
        self.d2 = SphericalDiopter(self.vertex_x + self.thickness, self.r2, self.aperture) # second diopter is in S2 (vertex_x + thickness)

    def get_index(self, wavelength): # calculates the medium index by the Cauchy's Law
    
        return self.n + self.cauchy_b / (wavelength**2) # n(lambda) = n + B / lambda^2
    
    def focal_length(self, wavelength=0.55): # calculates the focal length (cm) by the Gullstrand's formula

        n = self.get_index(wavelength) # gets index
        
        vergence = (n - 1.0) * ((1.0 / self.r1) - (1.0 / self.r2)+ ((n - 1.0) * self.thickness) / (n * self.r1 * self.r2)) # 1/f' = (n(lambda) - 1)(1/r1 - 1/r2 + (n(lambda)-1)e/(n(lambda)r1r2))
        
        if abs(vergence) < 1e-12: # prevents the division by 0
            return np.inf
        
        return 1.0 / vergence # 1/V = f'

    def trace_ray(self, ray): # computes the ray's path from its entry point to its exit point

        n_glass = self.get_index(ray.wavelength) # calculates the medium's index for the ray

    # entry
    
        hit1 = self.d1.intersect(ray) # finds the entry point 
        
        if hit1 is None: # if the ray misses the diopter
            return # no refraction

    # refraction (air n=1.0 -> medium n=n_glass)
    
        new_dir1 = self.d1.refract(ray, hit1, n1=1.0, n2=n_glass) # calculates the new direction vector of the ray
        
        ray.advance_to(hit1, new_direction=new_dir1) # makes the ray refract and propagate with its new direction vector

    # exit
    
        hit2 = self.d2.intersect(ray) # finds the exit point
        
        if hit2 is None: # if the ray exits by the sides
            return # no refraction

    # refraction (medium n=n_glass -> air n=1.0)
    
        new_dir2 = self.d2.refract(ray, hit2, n1=n_glass, n2=1.0) # calculates the final direction vector of the ray
        
        ray.advance_to(hit2, new_direction=new_dir2) # makes the ray refract and propagate with its final direction vector
        
    def move_to(self, new_vertex_x): # moves the lens

        self.vertex_x = float(new_vertex_x)
        self.d1 = SphericalDiopter(self.vertex_x, self.r1, self.aperture)
        self.d2 = SphericalDiopter(self.vertex_x + self.thickness, self.r2, self.aperture)
        
    def update_params(self, n=None, r1=None, r2=None, thickness=None, cauchy_b=None): # updates lens' parameters
        
        if n is not None:
            self.n = float(n) # updates the medium index
            
        if r1 is not None:
            self.r1 = float(r1) # updates the first diopter radius
            
        if r2 is not None:
            self.r2 = float(r2) # updates the second diopter radius
            
        if thickness is not None:
            self.thickness = float(thickness) # updates the lens thickness
        
        if cauchy_b is not None:
            self.cauchy_b = float(cauchy_b)  # updates the chromatic dispersion
            
        self.d1 = SphericalDiopter(self.vertex_x, self.r1, self.aperture) # updates the first diopter
        self.d2 = SphericalDiopter(self.vertex_x + self.thickness, self.r2, self.aperture) # updates the second diopter

#----------------------------------------------------------------------------------------------------------------------------
    
class OpticalSystem: # manages a multiple lenses system

    def __init__(self, lenses):
        self.lenses = list(lenses)

    def trace_ray(self, ray):
        
        def get_x(l): # gets the x coordinates of the current lens
            return l.vertex_x
        
        ordered_lenses = sorted(self.lenses, key=get_x) # sorts the lenses by their x coordinates

        for lens in ordered_lenses: # traces the rays 
            lens.trace_ray(ray)

        ray.propagate_free(25.0) # once the ray goes through the last lens, it continues its path w/o being refracted

#----------------------------------------------------------------------------------------------------------------------------

def create_parallel_beam(x_start, y_min, y_max, num_rays, angle_deg=0.0, wavelength=0.55, color="crimson"): # creates parallel beam (object at infinity) of n = num_rays rays, horizontal source's position "x_start", and width of y_max - y_min
    
    angle_rad = np.radians(angle_deg) # converts degrees in radians
    
    direction = [np.cos(angle_rad), np.sin(angle_rad)] # creates the unit direction vector of the beam 
    
    y_positions = np.linspace(y_min, y_max, num_rays) # creates the "starting line" of our rays
    
    return [Ray([x_start, y], direction, wavelength=wavelength, color=color) for y in y_positions] # creates a unique ray for every y_positions' element

#----------------------------------------------------------------------------------------------------------------------------

def create_point_source(origin, angle_min_deg, angle_max_deg, num_rays, wavelength=0.55, color="crimson"): # creates a point source ; each ray has its own direction and angles (in the angles interval)
    
    angles_rad = np.radians(np.linspace(angle_min_deg, angle_max_deg, num_rays)) # converts deg in rad and give each ray a starting angle
    
    rays = []
    
    for theta in angles_rad: # the loop runs every angles values in the given interval (angle_max - angle_min)
        
        direction = [np.cos(theta), np.sin(theta)] # creates a unit direction vector for each angle
        
        rays.append(Ray(origin, direction, wavelength=wavelength, color=color)) # creates a ray for that angle and adds it to our rays list
        
    return rays # returns the list full of rays 

