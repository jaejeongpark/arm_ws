from glob import glob
import os
from setuptools import find_packages, setup

package_name = 'arm_description'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # URDF / xacro 파일
        (os.path.join('share', package_name, 'urdf'),
            glob('urdf/*.xacro') + glob('urdf/*.urdf')),
        # 컨트롤러 설정 파일
        (os.path.join('share', package_name, 'config'),
            glob('config/*.yaml')),
        # 런치 파일
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.py') + glob('launch/*.xml')),
        # RViz 설정 파일
        (os.path.join('share', package_name, 'rviz'),
            glob('rviz/*.rviz')),
        # 메시 파일 (visual)
        *[
            (os.path.join('share', package_name, os.path.dirname(f)),
             [f])
            for f in glob('meshes/**/*', recursive=True)
            if os.path.isfile(f)
        ],
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='jaejeong',
    maintainer_email='140283595+jaejeongpark@users.noreply.github.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
        ],
    },
)
