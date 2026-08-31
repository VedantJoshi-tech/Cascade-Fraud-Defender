document.addEventListener('DOMContentLoaded', () => {
    // 1. Core Scene Setup
    const canvas = document.querySelector('#three-canvas');
    if (!canvas) return;

    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2(0x0a0a0c, 0.015); // Dark vignette edge fade

    // 2. Camera Setup (Isometric angle matching the image)
    const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 1000);
    camera.position.set(0, 35, 30); // Top-down angled view
    camera.lookAt(0, 0, 0);

    // 3. Renderer Setup
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

    // ==========================================
    // 4. Generate the "AI" Core Texture via Canvas
    // ==========================================
    function createAICoreTexture() {
      const c = document.createElement('canvas');
      c.width = 512; c.height = 512;
      const ctx = c.getContext('2d');

      // Voxel/Circuit background
      ctx.fillStyle = '#111';
      ctx.fillRect(0, 0, 512, 512);
      for(let i=0; i<800; i++) {
        ctx.fillStyle = Math.random() > 0.3 ? '#ff6600' : '#ffaa00';
        const s = Math.random() * 15 + 5;
        ctx.fillRect(Math.random()*512, Math.random()*512, s, s);
      }
      
      // Central Glow for text
      const gradient = ctx.createRadialGradient(256, 256, 10, 256, 256, 200);
      gradient.addColorStop(0, 'rgba(255, 200, 0, 0.9)');
      gradient.addColorStop(1, 'rgba(255, 100, 0, 0)');
      ctx.fillStyle = gradient;
      ctx.fillRect(0, 0, 512, 512);

      // "AI" Text
      ctx.fillStyle = '#ffffff';
      ctx.font = 'bold 220px Inter, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.shadowColor = '#ffaa00';
      ctx.shadowBlur = 30;
      ctx.fillText('AI', 256, 260);

      const texture = new THREE.CanvasTexture(c);
      return texture;
    }

    const aiTexture = createAICoreTexture();

    // ==========================================
    // 5. Materials & Geometry
    // ==========================================
    const darkMaterial = new THREE.MeshStandardMaterial({ 
      color: 0x161618, // Matte dark grey cubes
      roughness: 0.7, 
      metalness: 0.2 
    });
    
    const glowMaterial = new THREE.MeshBasicMaterial({ 
      color: 0xff6600, // Bright orange for streaks
    });

    const coreMaterialTop = new THREE.MeshBasicMaterial({ map: aiTexture });
    const coreMaterialSides = new THREE.MeshBasicMaterial({ 
      color: 0xff5500, wireframe: true // Simulates the glowing sides
    });

    const boxGeo = new THREE.BoxGeometry(1, 1, 1);
    
    // --- The Central "AI" Block ---
    const coreSize = 8;
    const aiCore = new THREE.Mesh(
      new THREE.BoxGeometry(coreSize, 3, coreSize),
      [
        coreMaterialSides, coreMaterialSides, // Right, Left
        coreMaterialTop, coreMaterialSides,   // Top, Bottom
        coreMaterialSides, coreMaterialSides  // Front, Back
      ]
    );
    aiCore.position.set(0, 1.5, 0);
    scene.add(aiCore);

    // --- The Surrounding Grid & Light Streaks ---
    const gridRange = 30;
    const blocks = [];

    for (let x = -gridRange; x <= gridRange; x+=1.2) {
      for (let z = -gridRange; z <= gridRange; z+=1.2) {
        
        // Skip the center where the AI core sits
        if (Math.abs(x) < coreSize/2 + 1 && Math.abs(z) < coreSize/2 + 1) continue;

        // Determine if this block is on the diagonal "X" paths
        const isDiagonal = Math.abs(Math.abs(x) - Math.abs(z)) < 0.5;
        const isDashed = Math.random() > 0.4; // Creates dashed lines of light
        
        const isGlowingStreak = isDiagonal && isDashed && Math.abs(x) < 25;

        // Randomize height based on distance
        let h = Math.random() * 1.5 + 0.1;
        if(Math.abs(x) > 15 || Math.abs(z) > 15) h += Math.random() * 3; // Taller at edges

        const mesh = new THREE.Mesh(boxGeo, isGlowingStreak ? glowMaterial : darkMaterial);
        mesh.position.set(x, h/2, z);
        mesh.scale.set(1.1, h, 1.1);
        
        scene.add(mesh);
        if(!isGlowingStreak) blocks.push({ mesh, originY: mesh.position.y });
      }
    }

    // ==========================================
    // 6. Lighting & Particles
    // ==========================================
    // Ambient light so dark blocks are visible
    scene.add(new THREE.AmbientLight(0xffffff, 0.3));

    // Giant orange core light
    const coreLight = new THREE.PointLight(0xff7700, 3, 50);
    coreLight.position.set(0, 5, 0);
    scene.add(coreLight);

    // Floating orange embers
    const particleCount = 200;
    const particleGeo = new THREE.BufferGeometry();
    const particlePos = new Float32Array(particleCount * 3);
    const particleVel = [];

    for(let i=0; i < particleCount; i++) {
      particlePos[i*3] = (Math.random() - 0.5) * 60; // x
      particlePos[i*3+1] = Math.random() * 20;       // y
      particlePos[i*3+2] = (Math.random() - 0.5) * 60; // z
      particleVel.push({
        y: Math.random() * 0.05 + 0.02,
        x: (Math.random() - 0.5) * 0.02
      });
    }

    particleGeo.setAttribute('position', new THREE.BufferAttribute(particlePos, 3));
    const particleMat = new THREE.PointsMaterial({
      color: 0xffaa00, size: 0.3, transparent: true, opacity: 0.8
    });
    
    const particles = new THREE.Points(particleGeo, particleMat);
    scene.add(particles);

    // ==========================================
    // 7. Animation Loop
    // ==========================================
    let time = 0;
    function animate() {
      requestAnimationFrame(animate);
      time += 0.02;

      // Pulse the central AI block
      aiCore.position.y = 1.5 + Math.sin(time * 2) * 0.2;
      coreLight.intensity = 3 + Math.sin(time * 3) * 1;

      // Slowly undulate the dark blocks
      blocks.forEach((data, i) => {
        data.mesh.position.y = data.originY + Math.sin(time + i*0.1) * 0.15;
      });

      // Float the embers
      const positions = particles.geometry.attributes.position.array;
      for(let i=0; i < particleCount; i++) {
        positions[i*3+1] += particleVel[i].y;
        positions[i*3] += particleVel[i].x;
        
        // Reset particle if it floats too high
        if(positions[i*3+1] > 25) {
          positions[i*3+1] = -2;
          positions[i*3] = (Math.random() - 0.5) * 60;
        }
      }
      particles.geometry.attributes.position.needsUpdate = true;

      renderer.render(scene, camera);
    }
    animate();

    // ==========================================
    // 8. Responsive Window Resizing
    // ==========================================
    window.addEventListener('resize', () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    });

    // Subtle parallax effect on mouse move
    document.addEventListener('mousemove', (e) => {
      const mouseX = (e.clientX / window.innerWidth) - 0.5;
      const mouseY = (e.clientY / window.innerHeight) - 0.5;
      camera.position.x = mouseX * 8;
      camera.position.z = 30 + (mouseY * 8);
      camera.lookAt(0, 0, 0);
    });
});
