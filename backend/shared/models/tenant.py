"""
Tenant data models
"""
from dataclasses import dataclass
from typing import Optional, Dict, Any
from enum import Enum

class TenantTier(Enum):
    """Tenant subscription tiers"""
    STARTER = "starter"
    BUSINESS = "business"
    ENTERPRISE = "enterprise"

class IsolationModel(Enum):
    """Multi-tenant isolation models"""
    POOL = "pool"      # Shared resources with RLS
    BRIDGE = "bridge"  # Dedicated S3 paths
    SILO = "silo"      # Fully isolated resources

@dataclass
class TenantConfig:
    """Tenant configuration"""
    tenant_id: str
    tenant_name: str
    tier: TenantTier
    isolation_model: IsolationModel
    s3_path: str
    athena_workgroup: str
    result_location: str
    quotas: Dict[str, Any]
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TenantConfig':
        """Create from dictionary"""
        return cls(
            tenant_id=data['tenant_id'],
            tenant_name=data['tenant_name'],
            tier=TenantTier(data['tier']),
            isolation_model=IsolationModel(data['isolation_model']),
            s3_path=data['s3_path'],
            athena_workgroup=data['athena_workgroup'],
            result_location=data['result_location'],
            quotas=data.get('quotas', {})
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'tenant_id': self.tenant_id,
            'tenant_name': self.tenant_name,
            'tier': self.tier.value,
            'isolation_model': self.isolation_model.value,
            's3_path': self.s3_path,
            'athena_workgroup': self.athena_workgroup,
            'result_location': self.result_location,
            'quotas': self.quotas
        }

@dataclass
class UserContext:
    """User context for requests"""
    user_id: str
    tenant_id: str
    email: str
    tier: TenantTier
    permissions: list[str]
    
    @classmethod
    def from_jwt(cls, jwt_claims: Dict[str, Any]) -> 'UserContext':
        """Extract from JWT claims"""
        return cls(
            user_id=jwt_claims['sub'],
            tenant_id=jwt_claims.get('custom:tenant_id'),
            email=jwt_claims.get('email'),
            tier=TenantTier(jwt_claims.get('custom:tier', 'starter')),
            permissions=jwt_claims.get('custom:permissions', '').split(',')
        )
