import os
import django
import sys

# Add the project directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')  
django.setup()

from django.contrib.auth.models import User, Group
from django.db import transaction
from base.models import District, OpdType, AreaProfile, UserProfile, DoctorProfile  

def create_data():
    """Create sample data for the application"""
    
    with transaction.atomic():
        # Create groups
        doctor_group, _ = Group.objects.get_or_create(name='doctor')
        area_group, _ = Group.objects.get_or_create(name='area')
        
        # Create regular users
        print("Creating regular users...")
        user_data = [
            {'username': 'ram', 'password': 'root1234', 'uname': 'Ram Kumar'},
            {'username': 'sham', 'password': 'root1234', 'uname': 'Sham Singh'},
        ]
        
        for user_info in user_data:
            user, created = User.objects.get_or_create(
                username=user_info['username'],
                defaults={
                    'first_name': user_info['uname'].split()[0],
                    'last_name': user_info['uname'].split()[1] if len(user_info['uname'].split()) > 1 else '',
                }
            )
            if created:
                user.set_password(user_info['password'])
                user.save()
                print(f"Created user: {user_info['username']}")
            else:
                print(f"User {user_info['username']} already exists")
        
        # Create doctor users 
        print("\nCreating doctor users...")
        doctor_data = [
            {'username': 'doc1', 'password': 'root1234', 'uname': 'Dr. Sharma'},
            {'username': 'doc2', 'password': 'root1234', 'uname': 'Dr. Verma'},
        ]
        
        for doc_info in doctor_data:
            user, created = User.objects.get_or_create(
                username=doc_info['username'],
                defaults={
                    'first_name': doc_info['uname'].split()[1] if len(doc_info['uname'].split()) > 1 else doc_info['uname'],
                    'last_name': doc_info['uname'].split()[2] if len(doc_info['uname'].split()) > 2 else '',
                }
            )
            if created:
                user.set_password(doc_info['password'])
                user.save()
                user.groups.add(doctor_group)
                print(f"Created doctor user: {doc_info['username']} and added to doctor group")
            else:
                print(f"Doctor user {doc_info['username']} already exists")
        
        # Create area users 
        print("\nCreating area users...")
        area_data = [
            {'username': 'reg1', 'password': 'root1234', 'uname': 'Regional Office 1'},
            {'username': 'reg2', 'password': 'root1234', 'uname': 'Regional Office 2'},
        ]
        
        for area_info in area_data:
            user, created = User.objects.get_or_create(
                username=area_info['username'],
                defaults={
                    'first_name': area_info['uname'],
                }
            )
            if created:
                user.set_password(area_info['password'])
                user.save()
                user.groups.add(area_group)
                print(f"Created area user: {area_info['username']} and added to area group")
            else:
                print(f"Area user {area_info['username']} already exists")
        
        # Create districts
        print("\nCreating districts...")
        districts = ['Shimla', 'Mandi']
        district_objects = {}
        
        for district_name in districts:
            district, created = District.objects.get_or_create(name=district_name)
            district_objects[district_name] = district
            if created:
                print(f"Created district: {district_name}")
            else:
                print(f"District {district_name} already exists")
        
        # Create OPD types
        print("\nCreating OPD types...")
        opd_types = ['Ortho', 'Neuro', 'Cardio']
        opd_type_objects = {}
        
        for opd_type_name in opd_types:
            opd_type, created = OpdType.objects.get_or_create(name=opd_type_name)
            opd_type_objects[opd_type_name] = opd_type
            if created:
                print(f"Created OPD type: {opd_type_name}")
            else:
                print(f"OPD type {opd_type_name} already exists")
        
        # Create Area Profiles for area users
        print("\nCreating Area Profiles...")
        area_users = User.objects.filter(username__in=['reg1', 'reg2'])
        
        for i, area_user in enumerate(area_users, 1):
            area_profile, created = AreaProfile.objects.get_or_create(
                user=area_user,
                defaults={
                    'uname': f'Area Profile {i}',
                    'uaddress': f'Address for Area Profile {i}',
                    'district': district_objects['Shimla'] if i == 1 else district_objects['Mandi'],
                }
            )
            
            # Add OPD types to area profile
            if created:
                area_profile.opd_types.add(*OpdType.objects.all())
                print(f"Created Area Profile for {area_user.username}")
            else:
                print(f"Area Profile for {area_user.username} already exists")
        
        # Create User Profiles for regular users
        print("\nCreating User Profiles...")
        regular_users = User.objects.filter(username__in=['ram', 'sham'])
        area_profiles = AreaProfile.objects.all()
        
        for i, regular_user in enumerate(regular_users, 1):
            user_profile, created = UserProfile.objects.get_or_create(
                user=regular_user,
                defaults={
                    'uname': regular_user.first_name + ' ' + regular_user.last_name,
                    'umobile': f'987654321{i}',
                    'uemail': f'{regular_user.username}@example.com',
                    'uaddress': f'Address for {regular_user.username}',
                    'gender': 'M',
                    'age': 25 + i,
                    'area_profile': area_profiles[i-1] if i <= len(area_profiles) else None,
                    'district': district_objects['Shimla'] if i == 1 else district_objects['Mandi'],
                }
            )
            if created:
                print(f"Created User Profile for {regular_user.username}")
            else:
                print(f"User Profile for {regular_user.username} already exists")
        
        # Create Doctor Profiles for doctor users
        print("\nCreating Doctor Profiles...")
        doctor_users = User.objects.filter(username__in=['doc1', 'doc2'])
        opd_types_list = list(OpdType.objects.all())
        
        for i, doctor_user in enumerate(doctor_users, 1):
            doctor_profile, created = DoctorProfile.objects.get_or_create(
                user=doctor_user,
                defaults={
                    'uname': f'Dr. {doctor_user.last_name}' if doctor_user.last_name else f'Dr. {doctor_user.username}',
                    'umobile': f'98765432{i+2}',
                    'uemail': f'{doctor_user.username}@example.com',
                    'uaddress': f'Clinic Address for {doctor_user.username}',
                    'gender': 'M',
                    'age': 35 + i,
                    'opd_type': opd_types_list[i-1] if i <= len(opd_types_list) else opd_types_list[0],
                    'area_profile': area_profiles[i-1] if i <= len(area_profiles) else None,
                    'district': district_objects['Shimla'] if i == 1 else district_objects['Mandi'],
                }
            )
            if created:
                print(f"Created Doctor Profile for {doctor_user.username}")
            else:
                print(f"Doctor Profile for {doctor_user.username} already exists")
        
        print("\nData creation completed successfully!")

if __name__ == "__main__":
    create_data()