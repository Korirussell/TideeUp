import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ShoppingCart, Heart, Trophy, MapPin, Users, Zap } from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { useAuth } from '../contexts/AuthContext';

const Home: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuth();

  const features = [
    {
      icon: ShoppingCart,
      title: 'Sales Marketplace',
      description: 'Buy and sell items within your campus community with intelligent dorm-based sorting.',
      color: 'text-blue-500',
      bgColor: 'bg-blue-50 dark:bg-blue-950',
    },
    {
      icon: Heart,
      title: 'TideeUp Community',
      description: 'Share items for free within your residential community and build reputation.',
      color: 'text-green-500',
      bgColor: 'bg-green-50 dark:bg-green-950',
    },
    {
      icon: Trophy,
      title: 'Leaderboards',
      description: 'Compete with your dorm-mates and earn badges for your contributions.',
      color: 'text-yellow-500',
      bgColor: 'bg-yellow-50 dark:bg-yellow-950',
    },
    {
      icon: MapPin,
      title: 'Geo-Spatial Intelligence',
      description: 'Find items sorted by distance from your dorm for maximum convenience.',
      color: 'text-purple-500',
      bgColor: 'bg-purple-50 dark:bg-purple-950',
    },
    {
      icon: Users,
      title: 'Verified Community',
      description: 'Only .edu email addresses allowed, creating a safe and trusted environment.',
      color: 'text-indigo-500',
      bgColor: 'bg-indigo-50 dark:bg-indigo-950',
    },
    {
      icon: Zap,
      title: 'Real-time Updates',
      description: 'Get instant notifications and live leaderboard updates via WebSocket.',
      color: 'text-orange-500',
      bgColor: 'bg-orange-50 dark:bg-orange-950',
    },
  ];

  const stats = [
    { label: 'Items Donated', value: '1,247', description: 'Saved from landfills' },
    { label: 'Active Users', value: '892', description: 'Across campus' },
    { label: 'Dorms Connected', value: '12', description: 'Residential halls' },
    { label: 'Items Sold', value: '3,456', description: 'Successful transactions' },
  ];

  return (
    <div className="space-y-8">
      {/* Hero Section */}
      <div className="text-center space-y-6">
        <div className="space-y-2">
          <h1 className="text-4xl font-bold tracking-tight text-foreground">
            Welcome to TideeUp
          </h1>
          <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
            The campus commerce platform that connects students through buying, selling, and giving.
            Build community while reducing waste and saving money.
          </p>
        </div>
        
        {user && (
          <div className="flex items-center justify-center space-x-4">
            <Badge variant="secondary" className="text-lg px-4 py-2">
              {user.reputation_score} Reputation Points
            </Badge>
            <Badge variant="outline" className="text-lg px-4 py-2">
              {user.total_donations} Donations
            </Badge>
          </div>
        )}

        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <Button size="lg" onClick={() => navigate('/sales')}>
            <ShoppingCart className="mr-2 h-5 w-5" />
            Browse Sales
          </Button>
          <Button size="lg" variant="outline" onClick={() => navigate('/tideup')}>
            <Heart className="mr-2 h-5 w-5" />
            Explore TideeUp
          </Button>
        </div>
      </div>

      {/* Stats Section */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {stats.map((stat, index) => (
          <Card key={index}>
            <CardContent className="p-6 text-center">
              <div className="text-2xl font-bold text-foreground">{stat.value}</div>
              <div className="text-sm text-muted-foreground">{stat.label}</div>
              <div className="text-xs text-muted-foreground mt-1">{stat.description}</div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Features Section */}
      <div className="space-y-6">
        <div className="text-center">
          <h2 className="text-3xl font-bold text-foreground">Why Choose TideeUp?</h2>
          <p className="text-muted-foreground mt-2">
            Built specifically for campus communities with features that matter to students.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feature, index) => {
            const Icon = feature.icon;
            return (
              <Card key={index} className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <div className={`w-12 h-12 rounded-lg ${feature.bgColor} flex items-center justify-center mb-4`}>
                    <Icon className={`h-6 w-6 ${feature.color}`} />
                  </div>
                  <CardTitle className="text-xl">{feature.title}</CardTitle>
                  <CardDescription className="text-base">
                    {feature.description}
                  </CardDescription>
                </CardHeader>
              </Card>
            );
          })}
        </div>
      </div>

      {/* Quick Actions */}
      <div className="space-y-6">
        <div className="text-center">
          <h2 className="text-3xl font-bold text-foreground">Quick Actions</h2>
          <p className="text-muted-foreground mt-2">
            Get started with these common tasks.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <Card className="hover:shadow-lg transition-shadow cursor-pointer" onClick={() => navigate('/sales')}>
            <CardHeader>
              <CardTitle className="flex items-center">
                <ShoppingCart className="mr-2 h-5 w-5 text-blue-500" />
                Browse Sales
              </CardTitle>
              <CardDescription>
                Find items for sale near your dorm, sorted by distance for convenience.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Button className="w-full">Start Shopping</Button>
            </CardContent>
          </Card>

          <Card className="hover:shadow-lg transition-shadow cursor-pointer" onClick={() => navigate('/tideup')}>
            <CardHeader>
              <CardTitle className="flex items-center">
                <Heart className="mr-2 h-5 w-5 text-green-500" />
                Free Items
              </CardTitle>
              <CardDescription>
                Discover free items in your dorm and claim them before they expire.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Button className="w-full" variant="outline">Explore Free Items</Button>
            </CardContent>
          </Card>

          <Card className="hover:shadow-lg transition-shadow cursor-pointer" onClick={() => navigate('/leaderboard')}>
            <CardHeader>
              <CardTitle className="flex items-center">
                <Trophy className="mr-2 h-5 w-5 text-yellow-500" />
                Leaderboard
              </CardTitle>
              <CardDescription>
                See who's leading in your dorm and compete for the top spot.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Button className="w-full" variant="outline">View Rankings</Button>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Call to Action */}
      <div className="text-center space-y-4 py-12">
        <h2 className="text-3xl font-bold text-foreground">Ready to Get Started?</h2>
        <p className="text-muted-foreground max-w-2xl mx-auto">
          Join thousands of students who are already using TideeUp to buy, sell, and share within their campus community.
        </p>
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <Button size="lg" onClick={() => navigate('/sales')}>
            Start Shopping
          </Button>
          <Button size="lg" variant="outline" onClick={() => navigate('/tideup')}>
            Donate Items
          </Button>
        </div>
      </div>
    </div>
  );
};

export default Home;
