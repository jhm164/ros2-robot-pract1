from setuptools import setup, find_packages
import os
from glob import glob

package_name = 'diffbot_description'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    include_package_data=True,
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/diffbot_description']),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'urdf'), glob('urdf/*.urdf')),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='sourabh',
    maintainer_email='sourabh@example.com',
    description='Simple diff drive robot description',
    license='Apache License 2.0',
)