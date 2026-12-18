# Sprint 1
Paquete de control de `turtlesim`. `g01_prii3_turtlesim` contiene el nodo `turtlesim_control`, que dibuja automáticamente los números `01`. Este nodo funciona como servidor del servicio `drawing_control` para controlar la ejecución del dibujo según el comando del cliente.
## Requerimientos
- Ubuntu 22.04
- ROS Humble

## Funcionamiento
Todas las terminales que se abran deben obtener el entorno ROS underlay:
```bash
source /opt/ros/humble/setup.bash
```
1. Clonar el repositorio:
```bash
# por ssh
git clone git@github.com:joelsnz/g01_prii3_ws.git
# o por https
git clone https://github.com/joelsnz/g01_prii3_ws.git
```
2. En la raíz del proyecto, conseguir dependencias y construir:
```bash
rosdep install -i --from-path src --rosdistro humble -y
colcon build
```
3. Desde la raíz del proyecto (`g01_prii3_ws/`) en otra terminal, obtener el entorno overlay y ejecutar:
```bash
source install/local_setup.bash
ros2 launch src/g01_prii3_turtlesim/launch/turtlesim_control_launch.xml
```
4. Para controlar la ejecución del dibujo:
```bash
ros2 service call /drawing_control g01_prii3_interfaces/srv/DrawingControl "{command: <command>}"
```
Los comandos disponibles son `resume`, `restart` y `stop`.

# Sprint 2
Se han creado dos paquetes, `g01_prii3_move_jetbot` y `g01_prii3_move_turtlebot`. El primer paquete contiene programas relacionados con el robot real, el segundo con la simulación Gazebo.

Ambos paquetes contienen exactamente los mismos nodos, (`draw_number` para el movimiento autónomo del robot y `collision_avoidance` para la evitación de obstáculos), pues los programas son directamente trasladables del robot a la simulación.

1. Como en el Sprint 1, clonar el repositorio.
2. También como en el Sprint 1, compilar.
3. Desde la raíz del proyecto, obtener overlay y ejecutar:
```bash
source install local_setup.bash
```
- En el caso de la simulación:
    1. Ejecutar uno de los dos nodos:
```bash
ros2 launch g01_prii3_move_turtlebot turtlebot_draw_number.py
```
o
```bash
ros2 launch g01_prii3_move_turtlebot turtlebot_collision_avoidance.py
```

- En el caso del robot real:
1. Conectarse al robot por ssh:
```bash
ssh jetbot@<ip> # contraseña: jetbot
```
2. Realizar pasos 1, 2 y 3 dentro del robot.
3. Ejecutar el nodo de control del robot:
```bash
ros2 launch jetbot_pro_ros2 jetbot.py
```
4. Ejecutar uno de los dos nodos:
```bash
ros2 run g01_prii3_move_jetbot draw_number
```
o
```bash
ros2 run g01_prii3_move_turtlebot collision_avoidance
```

4. Como en el Sprint 1, se puede pausar, reanudar y reiniciar el dibujo:
```bash
ros2 service call /drawing_control g01_prii3_interfaces/srv/DrawingControl "{command: <command>}"
```
Los comandos disponibles son `resume`, `restart` y `stop`.

# Sprint 3 
Se han creado dos paquetes, `g01_prii3_nav_jetbot` y `g01_prii3_nav_turtlebot`. El primer paquete contiene programas relacionados con el robot real, el segundo con la simulación Gazebo.

Ambos paquetes contienen exactamente los mismos nodos, (`predefined_navigation` para el movimiento predefinido del robot y `autonomous_navigation` para el movimiento por códigos ArUco), pues los programas son directamente trasladables del robot a la simulación.

En el caso de la simulación, ambos nodos abren RViz y Gazebo. En el caso de `predefined_navigation`, el robot simplemente se desplaza desde su posición inicial a una posición destino. En el caso de `autonomous_navigation`, el robot se mueve a una pose intermedia y lee el código ArUco en esta pose. Según el código, se moverá a una de tres posibles poses.

Para lanzarlos:
1. Como en anteriores sprints, clonar el repositorio.
2. También como anteriores sprints, compilar.
3. Desde la raíz del proyecto, obtener overlay y ejecutar:
```bash
source install local_setup.bash
```
4. Ejecutar uno de los dos nodos:
```bash
ros2 launch g01_prii3_nav_turtlebot predefined_navigation.launch.py
```
o
```bash
ros2 launch g01_prii3_nav_turtlebot autonomous_navigation.launch.py
```

# Sprint 4
Se ha creado el paquete `eurobot_gazebo`. Este paquete contiene los nodos (compatibles tanto con el robot simulado como con el robot real) y el mundo con el tablero sobre el que estará el robot.

Hay 3 nodos en este paquete:

- **odom.py**: Nodo de control por odometría. El robot inicia en el centro del tablero, recorre los 4 códigos ArUco en el tablero mediante posiciones prefijadas y vuelve al centro.
- **aruco.py**: Nodo de lectura de códigos ArUco. Solo usado en simulación, lee el topic de la cámara cenital, obtiene los códigos ArUco detectados y los publica cada uno en su propio topic.
- **vision.py**: Nodo de control por visión. Se realiza la misma secuencia que en `odom.py`, pero esta vez mediante visión, corrigiendo el error entre el ArUco del robot y el objetivo en el tablero.

El nodo `vision.py` solo se usa en simulación porque para el robot real hay una máquina publicando los códigos ArUco en el ROS_DOMAIN_NAMESPACE 28.

Para lanzarlos:
1. Como en anteriores sprints, clonar el repositorio.
2. También como anteriores sprints, compilar.
3. Desde la raíz del proyecto, obtener overlay y ejecutar:
```bash
source install/setup.bash
```
4. En el caso del robot simulado, lanzar el mundo en gazebo y el Nav2 con RViz:
```bash
ros2 launch eurobot_gazebo gazebo_world.launch.py
ros2 launch eurobot_gazebo navigation.launch.py
```
5. En el caso del robot real, lanzar el Nav2:
```bash
ros2 launch eurobot_gazebo nav.launch.py initial_x:=1.5 initial_y:=1.0 initial_yaw:=0.0
``` 
4. Ejecutar uno de los dos nodos en otra terminal:
```bash
ros2 launch eurobot_gazebo odom_robot.launch.py
```
o
```bash
ros2 launch eurobot_gazebo vision_robot.launch.py namespace:=robot1
```
