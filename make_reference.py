from pathlib import Path
import textwrap

pages = [
('Docker CLI reference', [
('docker ps', 'Lists running containers.'),
('docker ps -a', 'Lists all containers, including stopped ones.'),
('docker pull [image]:[tag]', 'Downloads an image from a registry.'),
('docker images', 'Lists locally available images.'),
('docker run [image]:[tag]', 'Creates and starts a container from an image.'),
('docker run -d [image]:[tag]', 'Runs a container in the background.'),
('docker run -d -p [host_port]:[container_port] [image]:[tag]', 'Runs in the background and publishes a container port to the host.'),
('docker run --name [name] -d -p [host_port]:[container_port] [image]:[tag]', 'Assigns a container name and publishes a port.'),
('docker logs [name_or_id]', 'Displays container logs.'),
('docker stop [name_or_id]', 'Stops a running container.'),
('docker start [name_or_id]', 'Starts an existing stopped container.'),
('docker rm [name_or_id]', 'Removes a stopped container.'),
('docker rmi [image_name_or_id]', 'Removes an image.'),
]),
('Build and manage services', [
('docker build -t [name]:[tag] .', 'Builds and tags an image using the current directory as the build context.'),
('docker exec -it [name_or_id] [command]', 'Runs an interactive command inside a running container.'),
('docker-compose up', 'Creates and starts services defined in the Compose file.'),
('docker-compose down', 'Stops and removes Compose containers and networks.'),
('docker compose up', 'Current Compose syntax for starting services.'),
('docker compose down', 'Current Compose syntax for stopping and removing services.'),
('docker run --help', 'Displays options for docker run.'),
('[command] --help', 'Displays help for the specified command.'),
]),
('Dockerfile instructions', [
('FROM ubuntu:18.04', 'Sets the base image for a build stage. The version shown is from the supplied example.'),
('COPY . /app/', 'Copies files from the build context into the image.'),
('COPY package.json /app/', 'Copies the specified file into the destination directory.'),
('COPY src /app/', 'Copies the contents of the source directory into the destination.'),
('WORKDIR /app', 'Sets the working directory for subsequent instructions.'),
('RUN npm install', 'Runs npm install during the image build.'),
('RUN apt-get update && apt-get install -y python3', 'Updates package lists and installs Python during the build.'),
('CMD ["node", "server.js"]', 'Sets the default command for the container.'),
]),
('Dockerfile instructions continued', [
('ENTRYPOINT ["executable", "param1", "param2"]', 'Sets the container executable and its default arguments.'),
('ADD . /app', 'Copies files into the image. ADD also supports local archive extraction and remote sources.'),
('EXPOSE 8080', 'Documents the intended container port. Publishing requires a runtime port mapping.'),
('ENV MY_NAME="John Doe"', 'Sets an environment variable.'),
('VOLUME /myvol', 'Declares a mount point for a volume.'),
('ARG VERSION=latest', 'Defines a build-time variable with a default value.'),
('USER myuser', 'Sets the user for subsequent build commands and container execution.'),
]),
]

def escape(s):
    return s.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')

objects = [b'<< /Type /Catalog /Pages 2 0 R >>', b'', b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>', b'<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>']
refs = []
for index, (title, entries) in enumerate(pages):
    ops = ['0.08 0.16 0.26 rg', '0 738 612 54 re f']
    def line(s, x, y, size, font='F1', color='0.12 0.18 0.25'):
        ops.append(f'{color} rg BT /{font} {size} Tf 1 0 0 1 {x} {y} Tm ({escape(s)}) Tj ET')
    line('DOCKER  /  QUICK REFERENCE', 42, 758, 13, color='1 1 1')
    line(title, 42, 708, 23)
    y = 674
    for cmd, desc in entries:
        ops.append(f'0.92 0.95 0.97 rg 42 {y-5} 528 22 re f')
        line(cmd, 49, y+2, 9, 'F2')
        y -= 21
        for part in textwrap.wrap(desc, 88):
            line(part, 49, y, 10)
            y -= 13
        y -= 13
    line(f'Docker reference     |     {index+1} / {len(pages)}', 42, 28, 9)
    stream = '\n'.join(ops).encode('ascii')
    page_id = len(objects)+1
    refs.append(f'{page_id} 0 R')
    objects.append(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {page_id+1} 0 R >>'.encode())
    objects.append(f'<< /Length {len(stream)} >>\nstream\n'.encode()+stream+b'\nendstream')
objects[1] = f'<< /Type /Pages /Count {len(refs)} /Kids [{" ".join(refs)}] >>'.encode()
data = bytearray(b'%PDF-1.4\n')
offsets = [0]
for i, obj in enumerate(objects, 1):
    offsets.append(len(data))
    data.extend(f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n')
xref = len(data)
data.extend(f'xref\n0 {len(offsets)}\n0000000000 65535 f \n'.encode())
for offset in offsets[1:]:
    data.extend(f'{offset:010d} 00000 n \n'.encode())
data.extend(f'trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode())
Path('Docker-CLI-Reference.pdf').write_bytes(data)
