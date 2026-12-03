import boto3
from .params import CONFIG

IAM = boto3.client('iam', config=CONFIG)

class ExtractIamPolicies:
    def query_all_iam_users(self):
        paginator = IAM.get_paginator('list_users') # Criando um paginator para listar os usuários

        # Coletando os usuarios
        users = []
        for page in paginator.paginate():
            users.extend(page['Users'])

        return users

    def query_all_iam_groups(self):
        paginator = IAM.get_paginator('list_groups')

        groups = []
        for page in paginator.paginate():
            groups.extend(page['Groups'])

        return groups

    def query_all_iam_roles(self):
        paginator = IAM.get_paginator('list_roles')  # Criando um paginator para listar as roles

        # Coletando as roles
        roles = []
        for page in paginator.paginate():
            roles.extend(page['Roles'])

        return roles

    def query_all_iam_roles_with_tags(self):
        paginator = IAM.get_paginator('list_roles')
        tag_paginator = IAM.get_paginator('list_role_tags')

        roles = []
        for page in paginator.paginate():
            for role in page['Roles']:
                # Coletando as tags da role
                tags = []
                for tag_page in tag_paginator.paginate(RoleName=role['RoleName']):
                    tags.extend(tag_page['Tags'])
                
                role['Tags'] = tags
                roles.append(role)

        return roles
    
    def query_iam_user_groups(self, user_names):
        groups = []

        for user_name in user_names:
            paginator = IAM.get_paginator('list_groups_for_user')
            for page in paginator.paginate(UserName=user_name):
                for group in page['Groups']:
                    groups.append({'UserName':user_name, 'GroupId':group['GroupId']})
        return groups

    def query_aim_all_policies(self):
        paginator = IAM.get_paginator('list_policies')

        policies = []
        for page in paginator.paginate():
            policies.extend(page['Policies'])

        return policies

    def query_iam_groups_policies(self, groups_names):
        policies=[]

        for group_name in groups_names:
            paginator = IAM.get_paginator('list_attached_group_policies')
            for page in paginator.paginate(GroupName=group_name):
                for policie in page['AttachedPolicies']:
                    policies.append({'GroupName':group_name, 'PolicyArn':policie['PolicyArn']})
        return policies

    def query_iam_policies_version(self, keys_values):
        docs = []

        for value in keys_values:
            response = IAM.get_policy_version(
                PolicyArn=value['Arn'],
                VersionId=value['DefaultVersionId']
            )

            docs.append({
                'PolicyArn': value['Arn'],
                'DefaultVersionId': value['DefaultVersionId'],
                'PolicyDocument': response['PolicyVersion']['Document'],
                'IsDefaultVersion': response['PolicyVersion']['IsDefaultVersion'],
                'CreateDate': response['PolicyVersion']['CreateDate'],
            })

        return docs

    def query_group_policies_inline(self, group_names):
        policies=[]
        docs=[]
        paginator = IAM.get_paginator('list_group_policies')

        for group_name in group_names:
            for page in paginator.paginate(GroupName=group_name):
                if(len(page['PolicyNames'])>0):
                    policies.append({'GroupName':group_name, 'PolicyNames':page['PolicyNames']})

        for policy in policies:
            group_name = policy['GroupName']
            for policy_name in policy['PolicyNames']:
                response = IAM.get_group_policy(GroupName=group_name, PolicyName=policy_name)
                docs.append({
                    'GroupName':response['GroupName'],
                    'PolicyName':response['PolicyName'],
                    'PolicyDocument':response['PolicyDocument']
                })

        return docs

    def query_user_policies_inline(self, user_names):
        policies=[]
        docs=[]
        paginator = IAM.get_paginator('list_user_policies')

        for user_name in user_names:            
            for page in paginator.paginate(UserName=user_name):
                if(len(page['PolicyNames'])>0):
                    policies.append({'UserName':user_name, 'PolicyNames':page['PolicyNames']})

        for policy in policies:
            user_name = policy['UserName']
            for policy_name in policy['PolicyNames']:
                response = IAM.get_user_policy(UserName=user_name, PolicyName=policy_name)
                docs.append({
                    'UserName':response['UserName'],
                    'PolicyName':response['PolicyName'],
                    'PolicyDocument':response['PolicyDocument']
                })
        return docs
    
    def query_attached_user_policies(self, user_names):
        policies=[]
        paginator = IAM.get_paginator('list_attached_user_policies')
        for user_name in user_names:
            # Cria um iterador para as páginas
            page_iterator = paginator.paginate(UserName=user_name)
            for page in page_iterator:
                for policy in page['AttachedPolicies']:
                    policies.append({
                        'UserName':user_name,
                        'PolicyName':policy['PolicyName'],
                        'PolicyArn':policy['PolicyArn']
                    })
        return policies

    def query_attached_role_policies(self, role_names):
        policies = []
        paginator = IAM.get_paginator('list_attached_role_policies')
        for role_name in role_names:
            # Cria um iterador para as páginas
            page_iterator = paginator.paginate(RoleName=role_name)
            for page in page_iterator:
                for policy in page['AttachedPolicies']:
                    policies.append({
                        'RoleName': role_name,
                        'PolicyName': policy['PolicyName'],
                        'PolicyArn': policy['PolicyArn']
                    })
        return policies

    def query_role_policies_inline(self, role_names):
        policies = []
        docs = []
        paginator = IAM.get_paginator('list_role_policies')

        for role_name in role_names:
            for page in paginator.paginate(RoleName=role_name):
                if len(page['PolicyNames']) > 0:
                    policies.append({'RoleName': role_name, 'PolicyNames': page['PolicyNames']})

        for policy in policies:
            role_name = policy['RoleName']
            for policy_name in policy['PolicyNames']:
                response = IAM.get_role_policy(RoleName=role_name, PolicyName=policy_name)
                docs.append({
                    'RoleName': response['RoleName'],
                    'PolicyName': response['PolicyName'],
                    'PolicyDocument': response['PolicyDocument']
                })

        return docs

    def query_user_access_keys(self, user_names):
        access_keys = []
        paginator = IAM.get_paginator('list_access_keys')

        for user_name in user_names:
            for page in paginator.paginate(UserName=user_name):
                for key in page['AccessKeyMetadata']:
                    access_keys.append({
                        'UserName': user_name,
                        'AccessKeyId': key['AccessKeyId'],
                        'Status': key['Status'],
                        'CreateDate': key['CreateDate']
                    })
        return access_keys
