<!DOCTYPE html>
<html>
<head>
    <title>Streamlit Pac-Man</title>
    <style>
        body {
            background-color: #000;
            color: #fff;
            display: flex;
            flex-direction: column;
            align-items: center;
            font-family: 'Courier New', Courier, monospace;
            margin: 0;
            overflow: hidden;
        }
        canvas {
            border: 4px solid #222;
            box-shadow: 0 0 20px rgba(33, 150, 243, 0.5);
            background-color: #000;
        }
        .ui {
            margin-top: 10px;
            text-align: center;
        }
        .controls {
            margin-top: 10px;
            font-size: 0.8em;
            color: #888;
        }
    </style>
</head>
<body>
    <div class="ui">
        <h1 style="color: #ff0; margin-bottom: 5px;">PAC-MAN</h1>
        <div id="score">Score: 0</div>
    </div>
    <canvas id="gameCanvas"></canvas>
    <div class="controls">방향키(Arrow Keys)를 사용하여 이동하세요</div>

    <script>
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');
        const scoreElement = document.getElementById('score');

        const SIZE = 20;
        const ROWS = 21;
        const COLS = 19;
        canvas.width = COLS * SIZE;
        canvas.height = ROWS * SIZE;

        let score = 0;
        let gameRunning = true;

        // 1: 벽, 0: 점(먹이), 2: 빈 공간
        const map = [
            [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
            [1,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,1],
            [1,0,1,1,0,1,1,1,0,1,0,1,1,1,0,1,1,0,1],
            [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
            [1,0,1,1,0,1,0,1,1,1,1,1,0,1,0,1,1,0,1],
            [1,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,1],
            [1,1,1,1,0,1,1,1,2,1,2,1,1,1,0,1,1,1,1],
            [2,2,2,1,0,1,2,2,2,2,2,2,2,1,0,1,2,2,2],
            [1,1,1,1,0,1,2,1,1,2,1,1,2,1,0,1,1,1,1],
            [2,2,2,2,0,2,2,1,2,2,2,1,2,2,0,2,2,2,2],
            [1,1,1,1,0,1,2,1,1,1,1,1,2,1,0,1,1,1,1],
            [2,2,2,1,0,1,2,2,2,2,2,2,2,1,0,1,2,2,2],
            [1,1,1,1,0,1,2,1,1,1,1,1,2,1,0,1,1,1,1],
            [1,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,1],
            [1,0,1,1,0,1,1,1,0,1,0,1,1,1,0,1,1,0,1],
            [1,0,0,1,0,0,0,0,0,2,0,0,0,0,0,1,0,0,1],
            [1,1,0,1,0,1,0,1,1,1,1,1,0,1,0,1,0,1,1],
            [1,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,1],
            [1,0,1,1,1,1,1,1,0,1,0,1,1,1,1,1,1,0,1],
            [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
            [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
        ];

        const pacman = {
            x: 9,
            y: 15,
            dir: 0, // 0: 정지, 1: 우, 2: 하, 3: 좌, 4: 상
            nextDir: 0,
            frame: 0
        };

        const ghosts = [
            { x: 9, y: 9, color: '#f00', dir: 1 },
            { x: 8, y: 9, color: '#ffb8ff', dir: 3 }
        ];

        function drawMap() {
            for (let r = 0; r < ROWS; r++) {
                for (let c = 0; c < COLS; c++) {
                    if (map[r][c] === 1) {
                        ctx.fillStyle = '#1919a6';
                        ctx.fillRect(c * SIZE, r * SIZE, SIZE, SIZE);
                    } else if (map[r][c] === 0) {
                        ctx.fillStyle = '#ffb8ae';
                        ctx.beginPath();
                        ctx.arc(c * SIZE + SIZE/2, r * SIZE + SIZE/2, 2, 0, Math.PI * 2);
                        ctx.fill();
                    }
                }
            }
        }

        function drawPacman() {
            ctx.fillStyle = '#ff0';
            const px = pacman.x * SIZE + SIZE/2;
            const py = pacman.y * SIZE + SIZE/2;
            
            ctx.beginPath();
            let startAngle = 0.2 * Math.PI;
            let endAngle = 1.8 * Math.PI;

            if (pacman.dir === 1) { startAngle = 0.2 * Math.PI; endAngle = 1.8 * Math.PI; }
            if (pacman.dir === 2) { startAngle = 0.7 * Math.PI; endAngle = 2.3 * Math.PI; }
            if (pacman.dir === 3) { startAngle = 1.2 * Math.PI; endAngle = 2.8 * Math.PI; }
            if (pacman.dir === 4) { startAngle = 1.7 * Math.PI; endAngle = 3.3 * Math.PI; }

            // 입 벌리는 효과
            const open = Math.sin(pacman.frame * 0.5) * 0.2;
            ctx.moveTo(px, py);
            ctx.arc(px, py, SIZE/2 - 2, startAngle + open, endAngle - open);
            ctx.lineTo(px, py);
            ctx.fill();
        }

        function drawGhosts() {
            ghosts.forEach(g => {
                ctx.fillStyle = g.color;
                const gx = g.x * SIZE + 2;
                const gy = g.y * SIZE + 2;
                ctx.fillRect(gx, gy, SIZE - 4, SIZE - 4);
                // 단순화된 눈
                ctx.fillStyle = '#fff';
                ctx.fillRect(gx+4, gy+4, 4, 4);
                ctx.fillRect(gx+10, gy+4, 4, 4);
            });
        }

        function update() {
            if (!gameRunning) return;
            pacman.frame++;

            // 방향 전환 시도
            let nx = pacman.x, ny = pacman.y;
            if (pacman.nextDir === 1) nx++;
            else if (pacman.nextDir === 2) ny++;
            else if (pacman.nextDir === 3) nx--;
            else if (pacman.nextDir === 4) ny--;

            if (map[ny] && map[ny][nx] !== 1) {
                pacman.dir = pacman.nextDir;
            }

            // 이동
            let tx = pacman.x, ty = pacman.y;
            if (pacman.dir === 1) tx++;
            else if (pacman.dir === 2) ty++;
            else if (pacman.dir === 3) tx--;
            else if (pacman.dir === 4) ty--;

            if (map[ty] && map[ty][tx] !== 1) {
                pacman.x = tx;
                pacman.y = ty;
            }

            // 먹이 체크
            if (map[pacman.y][pacman.x] === 0) {
                map[pacman.y][pacman.x] = 2;
                score += 10;
                scoreElement.innerText = "Score: " + score;
            }

            // 유령 이동 (간순 랜덤 루틴)
            ghosts.forEach(g => {
                if (pacman.frame % 2 === 0) {
                    let dirs = [1, 2, 3, 4];
                    let moveDir = g.dir;
                    let gx = g.x, gy = g.y;
                    
                    if (moveDir === 1) gx++; else if (moveDir === 2) gy++; else if (moveDir === 3) gx--; else if (moveDir === 4) gy--;

                    if (!map[gy] || map[gy][gx] === 1 || Math.random() < 0.1) {
                        g.dir = dirs[Math.floor(Math.random() * 4)];
                    } else {
                        g.x = gx; g.y = gy;
                    }
                }

                // 충돌 체크
                if (g.x === pacman.x && g.y === pacman.y) {
                    gameRunning = false;
                    alert("GAME OVER! Score: " + score);
                    location.reload();
                }
            });
        }

        function gameLoop() {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            drawMap();
            drawPacman();
            drawGhosts();
            update();
            setTimeout(() => requestAnimationFrame(gameLoop), 150);
        }

        window.addEventListener('keydown', e => {
            if (e.key === 'ArrowRight') pacman.nextDir = 1;
            if (e.key === 'ArrowDown') pacman.nextDir = 2;
            if (e.key === 'ArrowLeft') pacman.nextDir = 3;
            if (e.key === 'ArrowUp') pacman.nextDir = 4;
        });

        gameLoop();
    </script>
</body>
</html>
