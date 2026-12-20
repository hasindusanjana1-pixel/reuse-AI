
import * as THREE from "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js";

import { OrbitControls } from "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/controls/OrbitControls.js";

const host = document.getElementById("viewer");

if (host) {

    // SCENE
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xf5faf6);

    // CAMERA
    const camera = new THREE.PerspectiveCamera(
        45,
        1,
        0.1,
        1000
    );

    // RENDERER
    const renderer = new THREE.WebGLRenderer({
        antialias: true
    });

    renderer.setPixelRatio(
        Math.min(window.devicePixelRatio || 1, 2)
    );

    renderer.setSize(
        host.clientWidth,
        host.clientHeight
    );

    renderer.domElement.style.width = "100%";
    renderer.domElement.style.height = "100%";
    renderer.domElement.style.display = "block";

    host.replaceChildren(renderer.domElement);

    // MOUSE CONTROLS
    const controls = new OrbitControls(
        camera,
        renderer.domElement
    );

    controls.enableDamping = true;
    controls.dampingFactor = 0.05;

    controls.enableRotate = true;
    controls.enableZoom = true;
    controls.enablePan = true;

    controls.minDistance = 2;
    controls.maxDistance = 30;

    controls.target.set(0, 0, 0);

    // LIGHTING
    const ambientLight = new THREE.HemisphereLight(
        0xffffff,
        0x809080,
        2
    );

    scene.add(ambientLight);

    const light = new THREE.DirectionalLight(
        0xffffff,
        2
    );

    light.position.set(5, 8, 6);
    scene.add(light);

    // PRODUCT GROUP
    const group = new THREE.Group();
    scene.add(group);

    // MATERIALS
    const mat = new THREE.MeshStandardMaterial({
        color: 0x91b89b,
        roughness: 0.8
    });

    const dark = new THREE.MeshStandardMaterial({
        color: 0x54745d,
        roughness: 0.9
    });

    // BOX FUNCTION
    function box(x, y, z, sx, sy, sz, material = mat) {

        const geometry = new THREE.BoxGeometry(
            sx, sy, sz
        );

        const object = new THREE.Mesh(
            geometry,
            material
        );

        object.position.set(x, y, z);

        group.add(object);
    }

    // PRODUCT TYPE
    const title = document
        .querySelector("h1")
        ?.textContent.toLowerCase() || "";

    // PLANTER
    if (title.includes("planter")) {

        const pot = new THREE.Mesh(
            new THREE.CylinderGeometry(
                0.75,
                0.55,
                1.2,
                32,
                1,
                true
            ),
            mat
        );

        pot.position.y = 0.6;
        group.add(pot);

        box(
            0, 1.25, 0,
            1.2, 0.12, 1.2,
            dark
        );

    }

    // STORAGE BOX
    else if (title.includes("storage")) {

        box(
            0, 0.5, 0,
            2, 1, 1.5
        );

        box(
            0, 1.05, 0,
            2.05, 0.12, 1.55,
            dark
        );

    }

    // DESKTOP ORGANISER
    else {

        box(
            0, 0.1, 0,
            2.6, 0.2, 1.2
        );

        for (let x of [-0.8, 0, 0.8]) {

            box(
                x, 0.65, 0,
                0.65, 0.9, 1.05
            );

        }

        box(
            0, 1.15, 0,
            2.6, 0.12, 1.2,
            dark
        );

    }

    // AUTOMATIC MODEL CENTERING
    const bounds = new THREE.Box3().setFromObject(group);

    const center = bounds.getCenter(
        new THREE.Vector3()
    );

    const sphere = bounds.getBoundingSphere(
        new THREE.Sphere()
    );

    group.position.sub(center);

    // GRID
    const floor = new THREE.GridHelper(
        8,
        16,
        0xb7cbbd,
        0xd9e6dc
    );

    floor.position.y = bounds.min.y - center.y - 0.03;

    scene.add(floor);

    // CAMERA POSITIONING
    function updateCamera() {

        const width = Math.max(host.clientWidth, 1);
        const height = Math.max(host.clientHeight, 1);

        camera.aspect = width / height;

        const radius = Math.max(sphere.radius, 1);

        const distance =
            (radius / Math.sin(
                THREE.MathUtils.degToRad(camera.fov / 2)
            )) * 1.35;

        camera.position.set(
            distance * 0.85,
            distance * 0.65,
            distance
        );

        controls.target.set(0, 0, 0);

        camera.near = 0.1;
        camera.far = distance * 100;

        camera.updateProjectionMatrix();

        controls.update();

        renderer.setSize(width, height);
    }

    updateCamera();

    // ROTATION
    let rotating = true;

    function animate() {

        requestAnimationFrame(animate);

        if (rotating) {
            group.rotation.y += 0.004;
        }

        controls.update();

        renderer.render(scene, camera);
    }

    animate();

    // PAUSE / RESUME BUTTON
    const rotateBtn = document.getElementById("rotateBtn");

    if (rotateBtn) {

        rotateBtn.addEventListener("click", () => {

            rotating = !rotating;

            rotateBtn.textContent = rotating
                ? "Pause rotation"
                : "Resume rotation";

        });

    }

    // RESET VIEW BUTTON
    const resetBtn = document.getElementById("resetBtn");

    if (resetBtn) {

        resetBtn.addEventListener("click", () => {

            group.rotation.set(0, 0, 0);

            updateCamera();

        });

    }

    // RESPONSIVE RESIZE
    const observer = new ResizeObserver(() => {
        updateCamera();
    });

    observer.observe(host);

}