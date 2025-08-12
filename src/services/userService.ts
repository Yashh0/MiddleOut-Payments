import { PrismaClient, User } from '@prisma/client';

const prisma = new PrismaClient();

export interface CreateUserData {
  email: string;
  name?: string;
}

export interface UpdateUserData {
  email?: string;
  name?: string;
}

export class UserService {
  async getAllUsers(): Promise<User[]> {
    return await prisma.user.findMany({
      include: {
        payments: true,
      },
      orderBy: {
        createdAt: 'desc',
      },
    });
  }

  async getUserById(id: string): Promise<User | null> {
    return await prisma.user.findUnique({
      where: { id },
      include: {
        payments: true,
      },
    });
  }

  async getUserByEmail(email: string): Promise<User | null> {
    return await prisma.user.findUnique({
      where: { email },
      include: {
        payments: true,
      },
    });
  }

  async createUser(data: CreateUserData): Promise<User> {
    // Check if user already exists
    const existingUser = await this.getUserByEmail(data.email);
    if (existingUser) {
      throw new Error('User with this email already exists');
    }

    return await prisma.user.create({
      data,
      include: {
        payments: true,
      },
    });
  }

  async updateUser(id: string, data: UpdateUserData): Promise<User | null> {
    // Check if user exists
    const existingUser = await this.getUserById(id);
    if (!existingUser) {
      return null;
    }

    // If email is being updated, check if it's already taken
    if (data.email && data.email !== existingUser.email) {
      const userWithEmail = await this.getUserByEmail(data.email);
      if (userWithEmail) {
        throw new Error('Email is already taken');
      }
    }

    return await prisma.user.update({
      where: { id },
      data,
      include: {
        payments: true,
      },
    });
  }

  async deleteUser(id: string): Promise<boolean> {
    try {
      await prisma.user.delete({
        where: { id },
      });
      return true;
    } catch (error) {
      return false;
    }
  }
}
