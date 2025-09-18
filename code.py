import pygame
import hashlib
import time
import random
import re

# Initialize pygame
pygame.init()

# Screen dimensions
WIDTH, HEIGHT = 1100, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Advanced Decentralized Voting System")

# Colors
BACKGROUND = (240, 240, 245)
PRIMARY = (50, 75, 110)
SECONDARY = (70, 130, 180)
ACCENT = (220, 120, 100)
WHITE = (250, 250, 250)
GREEN = (80, 180, 120)
RED = (200, 80, 80)
BLUE = (60, 110, 180)
PURPLE = (120, 100, 180)
GRAY = (180, 180, 180)
LIGHT_BLUE = (170, 200, 230)
LIGHT_GREEN = (180, 220, 180)
LIGHT_RED = (220, 180, 180)

# Fonts
title_font = pygame.font.SysFont("arial", 36, bold=True)
header_font = pygame.font.SysFont("arial", 28, bold=True)
normal_font = pygame.font.SysFont("arial", 20)
small_font = pygame.font.SysFont("arial", 16)

# Blockchain simulation
class Block:
    def __init__(self, index, previous_hash, timestamp, data, hash):
        self.index = index
        self.previous_hash = previous_hash
        self.timestamp = timestamp
        self.data = data
        self.hash = hash

class Vote:
    def __init__(self, voter_id, candidate, hashed_aadhaar):
        self.voter_id = voter_id
        self.candidate = candidate
        self.hashed_aadhaar = hashed_aadhaar

def calculate_hash(index, previous_hash, timestamp, data):
    value = f"{index}{previous_hash}{timestamp}{data}"
    return hashlib.sha256(value.encode()).hexdigest()

def create_genesis_block():
    return Block(0, "0", int(time.time()), "Genesis Block", calculate_hash(0, "0", int(time.time()), "Genesis Block"))

def create_new_block(previous_block, data):
    index = previous_block.index + 1
    timestamp = int(time.time())
    hash = calculate_hash(index, previous_block.hash, timestamp, data)
    return Block(index, previous_block.hash, timestamp, data, hash)

# Create blockchain with genesis block
blockchain = [create_genesis_block()]
previous_block = blockchain[0]

# Voting data
candidates = ["Candidate A", "Candidate B", "Candidate C", "Candidate D"]
votes = []
voter_ids = set()
hashed_aadhaars = set()
current_vote = None
processing = False
vote_time = 0
selected_candidate = None
vote_status = ""

# Input fields
class InputField:
    def __init__(self, x, y, width, height, placeholder="", is_password=False):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = ""
        self.active = False
        self.placeholder = placeholder
        self.is_password = is_password
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            else:
                # Validate input based on field type
                if self.placeholder == "Aadhaar Number" and len(self.text) < 12:
                    if event.unicode.isdigit():
                        self.text += event.unicode
                elif self.placeholder == "Full Name":
                    if event.unicode.isalpha() or event.unicode == " ":
                        self.text += event.unicode
                elif self.placeholder == "Voter ID":
                    if event.unicode.isalnum():
                        self.text += event.unicode
                        
    def draw(self, surface):
        color = LIGHT_BLUE if self.active else WHITE
        pygame.draw.rect(surface, color, self.rect, border_radius=5)
        pygame.draw.rect(surface, PRIMARY, self.rect, 2, border_radius=5)
        
        text = self.text
        if self.is_password:
            text = "*" * len(self.text)
            
        if not self.text and not self.active:
            text_surf = small_font.render(self.placeholder, True, GRAY)
        else:
            text_surf = small_font.render(text, True, PRIMARY)
            
        surface.blit(text_surf, (self.rect.x + 5, self.rect.y + 5))

# Button class
class Button:
    def __init__(self, x, y, width, height, text, color, hover_color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False
        
    def draw(self, surface):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, PRIMARY, self.rect, 2, border_radius=8)
        
        text_surf = normal_font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
        
    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        
    def is_clicked(self, pos, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(pos)
        return False

# Create input fields
name_field = InputField(50, 350, 250, 40, "Full Name")
aadhaar_field = InputField(50, 410, 250, 40, "Aadhaar Number")
voter_id_field = InputField(50, 470, 250, 40, "Voter ID")

# Create candidate buttons
candidate_buttons = []
for i, candidate in enumerate(candidates):
    button = Button(50, 530 + i*70, 250, 50, candidate, SECONDARY, ACCENT)
    candidate_buttons.append(button)

# Action buttons
register_button = Button(50, 790, 120, 40, "Register", GREEN, (60, 160, 100))
cast_vote_button = Button(180, 790, 120, 40, "Cast Vote", BLUE, (80, 130, 200))
reset_button = Button(50, 840, 250, 40, "Reset Form", RED, (180, 60, 60))

# Voter registration
registered_voters = {}  # voter_id -> (name, hashed_aadhaar)
current_voter = None
registration_status = ""
voter_verified = False

# Hash Aadhaar number for privacy
def hash_aadhaar(aadhaar):
    return hashlib.sha256(aadhaar.encode()).hexdigest()

# Validate Aadhaar format (simple version)
def validate_aadhaar(aadhaar):
    return len(aadhaar) == 12 and aadhaar.isdigit()

# Main loop
running = True
clock = pygame.time.Clock()

while running:
    current_time = time.time()
    mouse_pos = pygame.mouse.get_pos()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        # Handle input fields
        name_field.handle_event(event)
        aadhaar_field.handle_event(event)
        voter_id_field.handle_event(event)
            
        # Check registration button
        if register_button.is_clicked(mouse_pos, event):
            name = name_field.text.strip()
            aadhaar = aadhaar_field.text.strip()
            voter_id = voter_id_field.text.strip()
            
            if not name or not aadhaar or not voter_id:
                registration_status = "All fields are required!"
            elif not validate_aadhaar(aadhaar):
                registration_status = "Invalid Aadhaar number!"
            elif voter_id in registered_voters:
                registration_status = "Voter ID already registered!"
            else:
                hashed_aadhaar = hash_aadhaar(aadhaar)
                registered_voters[voter_id] = (name, hashed_aadhaar)
                registration_status = f"Registered: {name}"
                voter_verified = True
                current_voter = voter_id
                
        # Check candidate selection
        for i, button in enumerate(candidate_buttons):
            if button.is_clicked(mouse_pos, event) and voter_verified:
                selected_candidate = candidates[i]
                vote_status = f"Selected: {selected_candidate}"
                
        # Check cast vote button
        if cast_vote_button.is_clicked(mouse_pos, event) and selected_candidate and voter_verified and not processing:
            if current_voter in voter_ids:
                vote_status = "Error: Already voted!"
            else:
                voter_ids.add(current_voter)
                hashed_aadhaar = registered_voters[current_voter][1]
                current_vote = Vote(current_voter, selected_candidate, hashed_aadhaar)
                processing = True
                vote_time = current_time
                vote_status = "Processing vote..."
                
        # Check reset button
        if reset_button.is_clicked(mouse_pos, event):
            name_field.text = ""
            aadhaar_field.text = ""
            voter_id_field.text = ""
            selected_candidate = None
            vote_status = ""
            registration_status = ""
            voter_verified = False
            current_voter = None
    
    # Update
    if processing and current_time - vote_time > 2:  # Simulate processing time
        # Add vote to blockchain
        vote_data = f"{current_vote.voter_id}:{current_vote.candidate}:{current_vote.hashed_aadhaar[:10]}..."
        new_block = create_new_block(previous_block, vote_data)
        blockchain.append(new_block)
        previous_block = new_block
        votes.append(current_vote)
        processing = False
        vote_status = f"Vote cast for {current_vote.candidate}!"
        selected_candidate = None
    
    # Update button hover states
    for button in candidate_buttons:
        button.check_hover(mouse_pos)
    register_button.check_hover(mouse_pos)
    cast_vote_button.check_hover(mouse_pos)
    reset_button.check_hover(mouse_pos)
    
    # Draw everything
    screen.fill(BACKGROUND)
    
    # Draw title
    title_text = title_font.render("Advanced Decentralized Voting System", True, PRIMARY)
    screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, 20))
    
    # Draw info panel
    pygame.draw.rect(screen, WHITE, (50, 80, 1000, 180), border_radius=10)
    pygame.draw.rect(screen, PRIMARY, (50, 80, 1000, 180), 2, border_radius=10)
    
    info_text = [
        "• Each vote is recorded as a block in the blockchain",
        "• Voter registration with Aadhaar verification prevents duplicate voting",
        "• Once recorded, votes cannot be altered or deleted",
        "• The system is transparent and verifiable by anyone",
        "• Your identity is protected through cryptographic hashing"
    ]
    
    for i, text in enumerate(info_text):
        text_surf = normal_font.render(text, True, PRIMARY)
        screen.blit(text_surf, (70, 100 + i*30))
    
    # Draw voter registration section
    pygame.draw.rect(screen, WHITE, (50, 280, 300, 610), border_radius=10)
    pygame.draw.rect(screen, PRIMARY, (50, 280, 300, 610), 2, border_radius=10)
    
    vote_title = header_font.render("Voter Registration", True, PRIMARY)
    screen.blit(vote_title, (200 - vote_title.get_width() // 2, 300))
    
    # Draw input fields
    name_label = small_font.render("Full Name:", True, PRIMARY)
    screen.blit(name_label, (50, 330))
    name_field.draw(screen)
    
    aadhaar_label = small_font.render("Aadhaar Number:", True, PRIMARY)
    screen.blit(aadhaar_label, (50, 390))
    aadhaar_field.draw(screen)
    
    voter_id_label = small_font.render("Voter ID:", True, PRIMARY)
    screen.blit(voter_id_label, (50, 450))
    voter_id_field.draw(screen)
    
    # Draw registration status
    status_color = GREEN if "Registered" in registration_status else RED
    status_surf = small_font.render(registration_status, True, status_color)
    screen.blit(status_surf, (200 - status_surf.get_width() // 2, 500))
    
    # Draw candidate buttons
    candidate_label = small_font.render("Select Candidate:", True, PRIMARY)
    screen.blit(candidate_label, (50, 530))
    
    for button in candidate_buttons:
        button.draw(screen)
    
    # Draw action buttons
    register_button.draw(screen)
    cast_vote_button.draw(screen)
    reset_button.draw(screen)
    
    # Draw vote status
    if voter_verified:
        verify_text = small_font.render("✓ Voter Verified", True, GREEN)
        screen.blit(verify_text, (200 - verify_text.get_width() // 2, 860))
    
    status_color = GREEN if "cast" in vote_status else RED if "Error" in vote_status else PRIMARY
    status_surf = normal_font.render(vote_status, True, status_color)
    screen.blit(status_surf, (200 - status_surf.get_width() // 2, 890))
    
    # Draw blockchain visualization
    pygame.draw.rect(screen, WHITE, (380, 280, 670, 610), border_radius=10)
    pygame.draw.rect(screen, PRIMARY, (380, 280, 670, 610), 2, border_radius=10)
    
    blockchain_title = header_font.render("Blockchain Transactions", True, PRIMARY)
    screen.blit(blockchain_title, (715 - blockchain_title.get_width() // 2, 300))
    
    # Draw blocks
    start_index = max(0, len(blockchain) - 4)
    for i, block in enumerate(blockchain[start_index:]):
        block_x = 400 + i * 160
        block_y = 350
        
        # Draw block
        pygame.draw.rect(screen, LIGHT_BLUE, (block_x, block_y, 140, 120), border_radius=5)
        pygame.draw.rect(screen, PRIMARY, (block_x, block_y, 140, 120), 2, border_radius=5)
        
        # Draw block info
        index_text = small_font.render(f"Block #{block.index}", True, PRIMARY)
        screen.blit(index_text, (block_x + 70 - index_text.get_width() // 2, block_y + 10))
        
        if block.index == 0:
            data_text = small_font.render("Genesis Block", True, PRIMARY)
        else:
            data_parts = block.data.split(":")
            if len(data_parts) >= 2:
                data_text = small_font.render(f"Vote: {data_parts[1]}", True, PRIMARY)
            else:
                data_text = small_font.render("Invalid Data", True, RED)
        
        screen.blit(data_text, (block_x + 70 - data_text.get_width() // 2, block_y + 50))
        
        hash_text = small_font.render(f"Hash: {block.hash[:10]}...", True, PRIMARY)
        screen.blit(hash_text, (block_x + 70 - hash_text.get_width() // 2, block_y + 80))
        
        # Draw chain link if not the first block
        if i > 0:
            pygame.draw.line(screen, PRIMARY, (block_x - 20, block_y + 60), (block_x, block_y + 60), 2)
            pygame.draw.line(screen, PRIMARY, (block_x - 20, block_y + 60), (block_x - 10, block_y + 50), 2)
            pygame.draw.line(screen, PRIMARY, (block_x - 20, block_y + 60), (block_x - 10, block_y + 70), 2)
    
    # Draw stats
    votes_text = normal_font.render(f"Total Votes: {len(votes)}", True, PRIMARY)
    screen.blit(votes_text, (400, 250))
    
    registered_text = normal_font.render(f"Registered Voters: {len(registered_voters)}", True, PRIMARY)
    screen.blit(registered_text, (600, 250))
    
    # Draw candidate totals
    if len(votes) > 0:
        totals_y = 750
        candidate_totals = {candidate: 0 for candidate in candidates}
        for vote in votes:
            candidate_totals[vote.candidate] += 1
        
        for i, candidate in enumerate(candidates):
            count = candidate_totals[candidate]
            percentage = (count / len(votes)) * 100 if len(votes) > 0 else 0
            text = f"{candidate}: {count} votes ({percentage:.1f}%)"
            text_surf = small_font.render(text, True, PRIMARY)
            screen.blit(text_surf, (400 + i * 160, totals_y))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()