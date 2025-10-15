import React, { useState } from 'react';
import { useQuery } from 'react-query';
import { Trophy, Medal, Crown, Star, Users, MapPin, Award } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Avatar, AvatarFallback, AvatarImage } from '../components/ui/Avatar';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/Select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/Tabs';
import axios from 'axios';
import { useAuth } from '../contexts/AuthContext';

interface LeaderboardEntry {
  user_id: number;
  user_name: string;
  dorm_name: string;
  rank: number;
  score: number;
  total_donations: number;
  badges: string[];
}

interface Dorm {
  id: number;
  name: string;
  latitude: number;
  longitude: number;
}

const Leaderboard: React.FC = () => {
  const [selectedDorm, setSelectedDorm] = useState<number | null>(null);
  const [activeTab, setActiveTab] = useState('campus');
  const { user } = useAuth();

  const { data: dorms } = useQuery<Dorm[]>(
    'dorms',
    async () => {
      const response = await axios.get('/auth/dorms');
      return response.data;
    }
  );

  const { data: campusLeaderboard, isLoading: campusLoading } = useQuery<LeaderboardEntry[]>(
    'campus-leaderboard',
    async () => {
      const response = await axios.get('/leaderboard/campus');
      return response.data;
    },
    {
      refetchInterval: 30000, // Refetch every 30 seconds
    }
  );

  const { data: dormLeaderboard, isLoading: dormLoading } = useQuery<LeaderboardEntry[]>(
    ['dorm-leaderboard', selectedDorm],
    async () => {
      if (!selectedDorm) return [];
      const response = await axios.get(`/leaderboard/dorm/${selectedDorm}`);
      return response.data;
    },
    {
      enabled: !!selectedDorm,
      refetchInterval: 30000,
    }
  );

  const getRankIcon = (rank: number) => {
    switch (rank) {
      case 1:
        return <Crown className="h-6 w-6 text-yellow-500" />;
      case 2:
        return <Medal className="h-6 w-6 text-gray-400" />;
      case 3:
        return <Medal className="h-6 w-6 text-amber-600" />;
      default:
        return <span className="text-lg font-bold text-muted-foreground">#{rank}</span>;
    }
  };

  const getRankColor = (rank: number) => {
    switch (rank) {
      case 1:
        return 'bg-gradient-to-r from-yellow-400 to-yellow-600 text-white';
      case 2:
        return 'bg-gradient-to-r from-gray-300 to-gray-500 text-white';
      case 3:
        return 'bg-gradient-to-r from-amber-500 to-amber-700 text-white';
      default:
        return 'bg-card border';
    }
  };

  const getBadgeIcon = (badge: string) => {
    switch (badge) {
      case 'first_donation':
        return <Star className="h-4 w-4 text-blue-500" />;
      case 'community_helper':
        return <Users className="h-4 w-4 text-green-500" />;
      case 'eco_warrior':
        return <Award className="h-4 w-4 text-emerald-500" />;
      case 'speed_donor':
        return <Trophy className="h-4 w-4 text-orange-500" />;
      case 'hall_champion':
        return <Crown className="h-4 w-4 text-purple-500" />;
      default:
        return <Award className="h-4 w-4 text-gray-500" />;
    }
  };

  const getBadgeLabel = (badge: string) => {
    switch (badge) {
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
        return badge.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase());
    }
  };

  const currentLeaderboard = activeTab === 'campus' ? campusLeaderboard : dormLeaderboard;
  const isLoading = activeTab === 'campus' ? campusLoading : dormLoading;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="text-center space-y-4">
        <div className="flex items-center justify-center gap-2">
          <Trophy className="h-8 w-8 text-yellow-500" />
          <h1 className="text-3xl font-bold text-foreground">Leaderboard</h1>
        </div>
        <p className="text-muted-foreground max-w-2xl mx-auto">
          Compete with your campus community and earn reputation points through donations and community engagement.
        </p>
      </div>

      {/* User Stats */}
      {user && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Avatar>
                <AvatarImage src="" alt={user.name} />
                <AvatarFallback>{user.name.charAt(0)}</AvatarFallback>
              </Avatar>
              Your Stats
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="text-center">
                <div className="text-2xl font-bold text-foreground">{user.reputation_score}</div>
                <div className="text-sm text-muted-foreground">Reputation Points</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-foreground">{user.total_donations}</div>
                <div className="text-sm text-muted-foreground">Items Donated</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-foreground">{user.total_claims}</div>
                <div className="text-sm text-muted-foreground">Items Claimed</div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Tabs */}
      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList className="grid w-full grid-cols-2">
          <TabsTrigger value="campus">Campus Leaderboard</TabsTrigger>
          <TabsTrigger value="dorm">Dorm Leaderboard</TabsTrigger>
        </TabsList>

        <TabsContent value="campus" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Trophy className="h-5 w-5" />
                Top Campus Contributors
              </CardTitle>
              <CardDescription>
                The most generous students across all dorms
              </CardDescription>
            </CardHeader>
            <CardContent>
              {isLoading ? (
                <div className="space-y-4">
                  {[...Array(10)].map((_, i) => (
                    <div key={i} className="flex items-center space-x-4 animate-pulse">
                      <div className="h-10 w-10 bg-muted rounded-full"></div>
                      <div className="flex-1 space-y-2">
                        <div className="h-4 bg-muted rounded w-1/4"></div>
                        <div className="h-3 bg-muted rounded w-1/2"></div>
                      </div>
                      <div className="h-6 bg-muted rounded w-16"></div>
                    </div>
                  ))}
                </div>
              ) : campusLeaderboard && campusLeaderboard.length > 0 ? (
                <div className="space-y-4">
                  {campusLeaderboard.map((entry, index) => (
                    <div
                      key={entry.user_id}
                      className={`flex items-center space-x-4 p-4 rounded-lg ${getRankColor(entry.rank)}`}
                    >
                      <div className="flex items-center justify-center w-8">
                        {getRankIcon(entry.rank)}
                      </div>
                      
                      <Avatar className="h-10 w-10">
                        <AvatarImage src="" alt={entry.user_name} />
                        <AvatarFallback>{entry.user_name.charAt(0)}</AvatarFallback>
                      </Avatar>
                      
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2">
                          <p className="font-semibold truncate">{entry.user_name}</p>
                          {entry.user_id === user?.id && (
                            <Badge variant="secondary">You</Badge>
                          )}
                        </div>
                        <div className="flex items-center gap-2 text-sm opacity-80">
                          <MapPin className="h-3 w-3" />
                          <span>{entry.dorm_name}</span>
                        </div>
                      </div>
                      
                      <div className="text-right">
                        <div className="text-lg font-bold">{entry.score} pts</div>
                        <div className="text-sm opacity-80">{entry.total_donations} donations</div>
                      </div>
                      
                      <div className="flex flex-wrap gap-1">
                        {entry.badges.slice(0, 3).map((badge) => (
                          <Badge key={badge} variant="outline" className="text-xs">
                            {getBadgeIcon(badge)}
                            <span className="ml-1 hidden sm:inline">
                              {getBadgeLabel(badge)}
                            </span>
                          </Badge>
                        ))}
                        {entry.badges.length > 3 && (
                          <Badge variant="outline" className="text-xs">
                            +{entry.badges.length - 3}
                          </Badge>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-8">
                  <Trophy className="h-12 w-12 mx-auto mb-4 text-muted-foreground opacity-50" />
                  <p className="text-muted-foreground">No leaderboard data available</p>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="dorm" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Users className="h-5 w-5" />
                Dorm Leaderboard
              </CardTitle>
              <CardDescription>
                Top contributors in your residential community
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="mb-4">
                <Select
                  value={selectedDorm?.toString() || ''}
                  onValueChange={(value) => setSelectedDorm(value ? parseInt(value) : null)}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Select a dorm" />
                  </SelectTrigger>
                  <SelectContent>
                    {dorms?.map((dorm) => (
                      <SelectItem key={dorm.id} value={dorm.id.toString()}>
                        {dorm.name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              {!selectedDorm ? (
                <div className="text-center py-8">
                  <Users className="h-12 w-12 mx-auto mb-4 text-muted-foreground opacity-50" />
                  <p className="text-muted-foreground">Select a dorm to view its leaderboard</p>
                </div>
              ) : isLoading ? (
                <div className="space-y-4">
                  {[...Array(10)].map((_, i) => (
                    <div key={i} className="flex items-center space-x-4 animate-pulse">
                      <div className="h-10 w-10 bg-muted rounded-full"></div>
                      <div className="flex-1 space-y-2">
                        <div className="h-4 bg-muted rounded w-1/4"></div>
                        <div className="h-3 bg-muted rounded w-1/2"></div>
                      </div>
                      <div className="h-6 bg-muted rounded w-16"></div>
                    </div>
                  ))}
                </div>
              ) : dormLeaderboard && dormLeaderboard.length > 0 ? (
                <div className="space-y-4">
                  {dormLeaderboard.map((entry, index) => (
                    <div
                      key={entry.user_id}
                      className={`flex items-center space-x-4 p-4 rounded-lg ${getRankColor(entry.rank)}`}
                    >
                      <div className="flex items-center justify-center w-8">
                        {getRankIcon(entry.rank)}
                      </div>
                      
                      <Avatar className="h-10 w-10">
                        <AvatarImage src="" alt={entry.user_name} />
                        <AvatarFallback>{entry.user_name.charAt(0)}</AvatarFallback>
                      </Avatar>
                      
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2">
                          <p className="font-semibold truncate">{entry.user_name}</p>
                          {entry.user_id === user?.id && (
                            <Badge variant="secondary">You</Badge>
                          )}
                        </div>
                        <div className="text-sm opacity-80">
                          {entry.total_donations} donations
                        </div>
                      </div>
                      
                      <div className="text-right">
                        <div className="text-lg font-bold">{entry.score} pts</div>
                      </div>
                      
                      <div className="flex flex-wrap gap-1">
                        {entry.badges.slice(0, 3).map((badge) => (
                          <Badge key={badge} variant="outline" className="text-xs">
                            {getBadgeIcon(badge)}
                            <span className="ml-1 hidden sm:inline">
                              {getBadgeLabel(badge)}
                            </span>
                          </Badge>
                        ))}
                        {entry.badges.length > 3 && (
                          <Badge variant="outline" className="text-xs">
                            +{entry.badges.length - 3}
                          </Badge>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-8">
                  <Users className="h-12 w-12 mx-auto mb-4 text-muted-foreground opacity-50" />
                  <p className="text-muted-foreground">No leaderboard data for this dorm</p>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Badge Information */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Award className="h-5 w-5" />
            Badge System
          </CardTitle>
          <CardDescription>
            Earn badges by contributing to your community
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            <div className="flex items-center space-x-3 p-3 rounded-lg bg-blue-50 dark:bg-blue-950">
              <Star className="h-5 w-5 text-blue-500" />
              <div>
                <div className="font-medium">First Donation</div>
                <div className="text-sm text-muted-foreground">Donate your first item</div>
              </div>
            </div>
            
            <div className="flex items-center space-x-3 p-3 rounded-lg bg-green-50 dark:bg-green-950">
              <Users className="h-5 w-5 text-green-500" />
              <div>
                <div className="font-medium">Community Helper</div>
                <div className="text-sm text-muted-foreground">Donate 10+ items</div>
              </div>
            </div>
            
            <div className="flex items-center space-x-3 p-3 rounded-lg bg-emerald-50 dark:bg-emerald-950">
              <Award className="h-5 w-5 text-emerald-500" />
              <div>
                <div className="font-medium">Eco-Warrior</div>
                <div className="text-sm text-muted-foreground">Donate 20+ items</div>
              </div>
            </div>
            
            <div className="flex items-center space-x-3 p-3 rounded-lg bg-orange-50 dark:bg-orange-950">
              <Trophy className="h-5 w-5 text-orange-500" />
              <div>
                <div className="font-medium">Speed Donor</div>
                <div className="text-sm text-muted-foreground">5+ items claimed within 24h</div>
              </div>
            </div>
            
            <div className="flex items-center space-x-3 p-3 rounded-lg bg-purple-50 dark:bg-purple-950">
              <Crown className="h-5 w-5 text-purple-500" />
              <div>
                <div className="font-medium">Hall Champion</div>
                <div className="text-sm text-muted-foreground">Top donor in your dorm</div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default Leaderboard;
