from rest_framework import serializers 
from core.models import User, FormView
from django.contrib.auth.hashers import make_password


class UserSerializer(serializers.ModelSerializer):
    password  = serializers.CharField(write_only=True, required=False)
    class Meta:
        model = User
        fields = ('id', 'username', 'name', 'first_name', 'last_name', 'phone', 'is_superuser', 'is_staff', 'email', 'password')

    def update(self, instance, validated_data):
        # password = validated_data.pop('password', None)  # Évite que le mot de passe soit mis à jour normalement

        # if password:
        #     instance.password = make_password(password)  # Hacher le mot de passe

        # for attr, value in validated_data.items():
        #     setattr(instance, attr, value)  # Mise à jour des autres champs

        # instance.save()  # Sauvegarde finale

        password = validated_data.get('password', None)
        if password:
            validated_data['password'] = make_password(password)
        
        return super().update(instance, validated_data)


class FormViewSerializer(serializers.ModelSerializer):

    class Meta:
        model = FormView
        fields = ['id', 'description', 'controller', 'ui', 'addon', 'dashboardLayouting']
