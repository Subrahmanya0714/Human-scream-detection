// Background bubble effects
document.addEventListener('DOMContentLoaded', function() {
    const bubbleBackground = document.getElementById('bubble-background');
    
    // Create floating bubbles
    function createBubbles() {
        const bubbleCount = 15;
        
        for (let i = 0; i < bubbleCount; i++) {
            const bubble = document.createElement('div');
            bubble.classList.add('bubble');
            
            // Random size between 20px and 120px
            const size = Math.random() * 100 + 20;
            bubble.style.width = `${size}px`;
            bubble.style.height = `${size}px`;
            
            // Random position
            bubble.style.left = `${Math.random() * 100}%`;
            bubble.style.top = `${Math.random() * 100}%`;
            
            // Random animation delay and duration
            const delay = Math.random() * 10;
            const duration = 15 + Math.random() * 20;
            bubble.style.animationDelay = `${delay}s`;
            bubble.style.animationDuration = `${duration}s`;
            
            // Random opacity
            bubble.style.opacity = Math.random() * 0.5 + 0.3;
            
            bubbleBackground.appendChild(bubble);
        }
    }
    
    // Mouse move interaction
    document.addEventListener('mousemove', function(e) {
        const bubbles = document.querySelectorAll('.bubble');
        const mouseX = e.clientX;
        const mouseY = e.clientY;
        
        bubbles.forEach(bubble => {
            const rect = bubble.getBoundingClientRect();
            const bubbleX = rect.left + rect.width / 2;
            const bubbleY = rect.top + rect.height / 2;
            
            const distance = Math.sqrt(Math.pow(mouseX - bubbleX, 2) + Math.pow(mouseY - bubbleY, 2));
            
            // Only affect bubbles within 300px of the cursor
            if (distance < 300) {
                // Calculate movement direction (away from cursor)
                const angle = Math.atan2(bubbleY - mouseY, bubbleX - mouseX);
                
                // Movement strength inversely proportional to distance (closer = stronger)
                const strength = Math.min(40, 10000 / (distance + 100));
                
                // Apply transformation
                const moveX = Math.cos(angle) * strength;
                const moveY = Math.sin(angle) * strength;
                
                bubble.style.transform = `translate(${moveX}px, ${moveY}px)`;
            } else {
                // Reset position when cursor moves away
                bubble.style.transform = 'translate(0, 0)';
            }
        });
    });
    
    // Initialize bubbles
    createBubbles();
});