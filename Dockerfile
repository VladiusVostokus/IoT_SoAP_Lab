
FROM ubuntu:20.04
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y vim iproute2 iputils-ping net-tools netcat tcpdump
RUN apt-get install -y python3-pip
RUN apt-get install -y openssh-server
RUN echo 'root:12345' | chpasswd
RUN pip3 install aiocoap==0.4.7
ENTRYPOINT ["/usr/sbin/init"]
