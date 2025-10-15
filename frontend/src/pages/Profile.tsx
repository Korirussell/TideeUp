import React, { useState } from 'react';
import { useQuery } from 'react-query';
import { User, Mail, MapPin, Award, Edit, Save, X, Camera } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Input } from '../components/ui/Input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/Select';
import { Avatar, AvatarFallback, AvatarImage } from '../components/ui/Avatar';
import { useAuth } from '../contexts/AuthContext';
import axios from 'axios';
import toast from 'react-hot-toast';

interface UserProfile {
  id: number;
  email: string;
  name: string;
  dorm_id: number;
  dorm_name: string;
  role: string;
  reputation_score: number;
  total_donations: number;
  total_claims: number;
  created_at: string;
  badges: Array<{
    id: number;
    badge_type: string;
    earned_at: string;
  }>;
}

interface Dorm {
  id: number;
  name: string;
  latitude: number;
  longitude: number;
}

const Profile: React.FC = () => {
  const { user, logout } = useAuth();
  const [isEditing, setIsEditing] = useState(false);
  const [editedName, setEditedName] = useState(user?.name || '');
  const [editedDormId, setEditedDormId] = useState(user?.dorm_id || 0);
  const [editedRole, setEditedRole] = useState(user?.role || '');

  const { data: profile, isLoading, refetch } = useQuery<UserProfile>(
    'user-profile',
    async () => {
      const response = await axios.get('/auth/me');
      return response.data;
    }
  );

  const { data: dorms } = useQuery<Dorm[]>(
    'dorms',
    async () => {
      const response = await axios.get('/auth/dorms');
      return response.data;
    }
  );

  const handleSave = async () => {
    try {
      await axios.put(`/auth/users/${user?.id}`, {
        name: editedName,
        dorm_id: editedDormId,
        role: editedRole,
      });
      toast.success('Profile updated successfully!');
      setIsEditing(false);
      refetch();
    } catch (error) {
      toast.error('Failed to update profile');
    }
  };

  const handleCancel = () => {
    setEditedName(user?.name || '');
    setEditedDormId(user?.dorm_id || 0);
    setEditedRole(user?.role || '');
    setIsEditing(false);
  };

  const getBadgeIcon = (badgeType: string) => {
    switch (badgeType) {
      case 'first_donation':
        return '⭐';
      case 'community_helper':
        return '👥';
      case 'eco_warrior':
        return '🌱';
      case 'speed_donor':
        return '⚡';
      case 'hall_champion':
        return '👑';
      default:
        return '🏆';
    }
  };

  const getBadgeLabel = (badgeType: string) => {
    switch (badgeType) {
      case 'first_donation':
        return 'First Donation';
      case 'community_helper':
        return 'Community Helper';
      case 'eco_warrior':
        return 'Eco-Warrior';
      case 'speed_donor':
        return 'Speed Donor';
      case 'hall_champion':
        return 'Hall Champion';
      default:
        return badgeType.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase());
    }
  };

  const getRoleLabel = (role: string) => {
    switch (role) {
      case 'buyer':
        return 'Buyer';
      case 'seller':
        return 'Seller';
      case 'donor':
        return 'Donor';
      case 'receiver':
        return 'Receiver';
      default:
        return role.charAt(0).toUpperCase() + role.slice(1);
    }
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="animate-pulse">
          <div className="h-8 bg-muted rounded w-1/4 mb-2"></div>
          <div className="h-4 bg-muted rounded w-1/2"></div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {[...Array(2)].map((_, i) => (
            <Card key={i} className="animate-pulse">
              <CardContent className="p-6">
                <div className="h-4 bg-muted rounded mb-2"></div>
                <div className="h-8 bg-muted rounded w-1/2"></div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-3xl font-bold text-foreground">Profile</h1>
          <p className="text-muted-foreground">
            Manage your account settings and view your achievements
          </p>
        </div>
        <div className="flex gap-2">
          {isEditing ? (
            <>
              <Button onClick={handleSave} className="flex items-center gap-2">
                <Save className="h-4 w-4" />
                Save Changes
              </Button>
              <Button variant="outline" onClick={handleCancel} className="flex items-center gap-2">
                <X className="h-4 w-4" />
                Cancel
              </Button>
            </>
          ) : (
            <Button onClick={() => setIsEditing(true)} className="flex items-center gap-2">
              <Edit className="h-4 w-4" />
              Edit Profile
            </Button>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Profile Information */}
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <User className="h-5 w-5" />
                Personal Information
              </CardTitle>
              <CardDescription>
                Your basic profile information
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center space-x-4">
                <Avatar className="h-20 w-20">
                  <AvatarImage src="" alt={profile?.name} />
                  <AvatarFallback className="text-lg">
                    {profile?.name?.charAt(0)}
                  </AvatarFallback>
                </Avatar>
                <div className="flex-1">
                  {isEditing ? (
                    <Input
                      value={editedName}
                      onChange={(e) => setEditedName(e.target.value)}
                      className="text-xl font-semibold"
                    />
                  ) : (
                    <h2 className="text-xl font-semibold text-foreground">
                      {profile?.name}
                    </h2>
                  )}
                  <div className="flex items-center gap-2 mt-1">
                    <Mail className="h-4 w-4 text-muted-foreground" />
                    <span className="text-sm text-muted-foreground">
                      {profile?.email}
                    </span>
                  </div>
                </div>
                {isEditing && (
                  <Button variant="outline" size="icon">
                    <Camera className="h-4 w-4" />
                  </Button>
                )}
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-sm font-medium text-foreground">Dorm/Residence</label>
                  {isEditing ? (
                    <Select value={editedDormId.toString()} onValueChange={(value) => setEditedDormId(parseInt(value))}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select dorm" />
                      </SelectTrigger>
                      <SelectContent>
                        {dorms?.map((dorm) => (
                          <SelectItem key={dorm.id} value={dorm.id.toString()}>
                            {dorm.name}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  ) : (
                    <div className="flex items-center gap-2">
                      <MapPin className="h-4 w-4 text-muted-foreground" />
                      <span className="text-foreground">{profile?.dorm_name}</span>
                    </div>
                  )}
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium text-foreground">Primary Role</label>
                  {isEditing ? (
                    <Select value={editedRole} onValueChange={setEditedRole}>
                      <SelectTrigger>
                        <SelectValue placeholder="Select role" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="buyer">Buyer</SelectItem>
                        <SelectItem value="seller">Seller</SelectItem>
                        <SelectItem value="donor">Donor</SelectItem>
                        <SelectItem value="receiver">Receiver</SelectItem>
                      </SelectContent>
                    </Select>
                  ) : (
                    <Badge variant="outline">
                      {getRoleLabel(profile?.role || '')}
                    </Badge>
                  )}
                </div>
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium text-foreground">Member Since</label>
                <p className="text-foreground">
                  {profile?.created_at ? new Date(profile.created_at).toLocaleDateString('en-US', {
                    year: 'numeric',
                    month: 'long',
                    day: 'numeric'
                  }) : 'N/A'}
                </p>
              </div>
            </CardContent>
          </Card>

          {/* Statistics */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Award className="h-5 w-5" />
                Statistics
              </CardTitle>
              <CardDescription>
                Your contribution to the community
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div className="text-center">
                  <div className="text-3xl font-bold text-foreground mb-2">
                    {profile?.reputation_score || 0}
                  </div>
                  <div className="text-sm text-muted-foreground">Reputation Points</div>
                </div>
                <div className="text-center">
                  <div className="text-3xl font-bold text-foreground mb-2">
                    {profile?.total_donations || 0}
                  </div>
                  <div className="text-sm text-muted-foreground">Items Donated</div>
                </div>
                <div className="text-center">
                  <div className="text-3xl font-bold text-foreground mb-2">
                    {profile?.total_claims || 0}
                  </div>
                  <div className="text-sm text-muted-foreground">Items Claimed</div>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Badges and Achievements */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Award className="h-5 w-5" />
                Badges & Achievements
              </CardTitle>
              <CardDescription>
                Your earned badges and achievements
              </CardDescription>
            </CardHeader>
            <CardContent>
              {profile?.badges && profile.badges.length > 0 ? (
                <div className="space-y-3">
                  {profile.badges.map((badge) => (
                    <div key={badge.id} className="flex items-center space-x-3 p-3 rounded-lg bg-muted">
                      <div className="text-2xl">
                        {getBadgeIcon(badge.badge_type)}
                      </div>
                      <div className="flex-1">
                        <div className="font-medium text-foreground">
                          {getBadgeLabel(badge.badge_type)}
                        </div>
                        <div className="text-sm text-muted-foreground">
                          Earned {new Date(badge.earned_at).toLocaleDateString('en-US', {
                            month: 'short',
                            year: 'numeric'
                          })}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-8">
                  <Award className="h-12 w-12 mx-auto mb-4 text-muted-foreground opacity-50" />
                  <p className="text-muted-foreground">No badges earned yet</p>
                  <p className="text-sm text-muted-foreground mt-2">
                    Start donating items to earn your first badge!
                  </p>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Account Actions */}
          <Card>
            <CardHeader>
              <CardTitle>Account Actions</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <Button variant="outline" className="w-full justify-start">
                <Edit className="h-4 w-4 mr-2" />
                Change Password
              </Button>
              <Button variant="outline" className="w-full justify-start">
                <Mail className="h-4 w-4 mr-2" />
                Email Preferences
              </Button>
              <Button 
                variant="destructive" 
                className="w-full justify-start"
                onClick={() => {
                  if (window.confirm('Are you sure you want to logout?')) {
                    logout();
                  }
                }}
              >
                <X className="h-4 w-4 mr-2" />
                Logout
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default Profile;
