# -*- coding: utf-8 -*-
"""
Created on Sat Nov 28 13:00:36 2026

@author: telem
"""

import numpy as np
import matplotlib.pyplot as plt

#----------------------------------------------------------------------------------------------------------------------------

def setup_scene(x_lim=(-10, 10), y_lim=(-5, 5)): # creates the 2D environment
    
    fig, ax = plt.subplots(figsize=(10, 5)) # creates the plane (10*5) and axes
    
    ax.axhline(0, color="gray", linestyle="--", linewidth=0.8, alpha=0.7) # draw the optical axis
    
    ax.set_aspect("equal") # sets aspect ratio to 1:1
    
    ax.set_xlim(x_lim)
    ax.set_ylim(y_lim)
    ax.grid(True, alpha=0.2)
    ax.set_xlabel("Position x (cm)")
    ax.set_ylabel("Position y (cm)")
    
    return fig, ax

#----------------------------------------------------------------------------------------------------------------------------

def draw_rays(ax, rays, linewidth=1.2, alpha=0.85): # draws the rays
    
    for ray in rays: # runs every ray saved in rays
        
        pts = np.array(ray.path) # converts the ray's path into a nx2 array
        
        ax.plot(pts[:, 0], pts[:, 1], color=ray.color, linewidth=linewidth, alpha=alpha) # connects the (x,y)i with the (x,y)i+1
        
#----------------------------------------------------------------------------------------------------------------------------

def draw_diopter(ax, diopter, color="steelblue", linewidth=2.0): # draws the diopter
    
    y = np.linspace(-diopter.aperture / 2, diopter.aperture / 2, 200) # stores n values between -h/2 and h/2 (aperture)
    
    x = diopter.center[0] - np.sign(diopter.radius) * np.sqrt(diopter.radius**2 - y**2) # creates n x values for the diopter equation : (x - xc)^2 + y^2 = R^2 => x = xc +- sqrt(R^2 - y^2)
    
    ax.plot(x, y, color=color, linewidth=linewidth) # connects the points creating an arc
    
#----------------------------------------------------------------------------------------------------------------------------

def draw_lens(ax, lens, color="steelblue", fill_color="lightblue", alpha=0.4): # draws a thick lens

    y = np.linspace(-lens.aperture / 2, lens.aperture / 2, 200) # stores n values between -h/2 and h/2 (aperture)
    
    x1 = lens.d1.center[0] - np.sign(lens.d1.radius) * np.sqrt(lens.d1.radius**2 - y**2) # creates n x1 values 

    x2 = lens.d2.center[0] - np.sign(lens.d2.radius) * np.sqrt(lens.d2.radius**2 - y**2)# creates n x2 values

    ax.fill_betweenx(y, x1, x2, color=fill_color, alpha=alpha) # colors the medium of the lens

    ax.plot(x1, y, color=color, linewidth=1.8) # draws the outline of the first diopter
    
    ax.plot(x2, y, color=color, linewidth=1.8) # draws the outline of the second diopter
    
    ax.plot([x1[0], x2[0]], [y[0], y[0]], color=color, linewidth=1.8) # draws the bottom edge
    
    ax.plot([x1[-1], x2[-1]], [y[-1], y[-1]], color=color, linewidth=1.8) # draws the top edge